# VALISOA — Backend Intelligence Conversationnelle

Architecture hybride : **text-to-SQL** (questions chiffrées sur `gold.*` —
Production, Énergie, Prix Marché) + **RAG** (questions documentaires /
méthodologiques), routées automatiquement par un classifieur d'intention.

---

## 1. Installation de l'environnement Python

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows Git Bash : source .venv/Scripts/activate
pip install -r requirements.txt
```

Créez le fichier `scripts/__init__.py` (vide) — nécessaire pour exécuter
les scripts du dossier `scripts/` en tant que module Python (voir §5) :

```bash
type nul > scripts\__init__.py          # Windows CMD
# ou
New-Item scripts\__init__.py -ItemType File   # PowerShell
```

## 2. Configuration

```bash
cp .env.example .env
```

Éditez `.env` :
- `MISTRAL_API_KEY` — votre clé API Mistral
- `PG_HOST` / `PG_PORT` — `127.0.0.1` / `5434` si vous testez en local
  hors Docker (le port hôte exposé du conteneur Postgres, pas le port
  interne 5432)
- `PG_USER` / `PG_PASSWORD` — utilisez le rôle restreint
  `valisoa_chat_ro` (voir §4), **pas** le compte `airflow` superuser

## 3. Activer pgvector sur le Postgres existant

Le Postgres du pipeline (`data_pipeline-postgres-1`, image `postgres:15`
standard) n'inclut pas pgvector par défaut. Plutôt que de changer
d'image (source d'incompatibilités constatées avec le reste de
l'architecture), on installe l'extension **directement dans le
conteneur en cours d'exécution** :

```bash
docker exec -it -u root data_pipeline-postgres-1 bash -c \
  "apt-get update && apt-get install -y postgresql-15-pgvector"

docker exec -it data_pipeline-postgres-1 psql -U airflow -d airflow \
  -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

⚠️ **Cette installation ne survit pas à un `docker compose down`/
`--force-recreate` du conteneur Postgres** — le conteneur repart alors
de l'image d'origine sans pgvector. Si ça arrive, relancez simplement
les deux commandes ci-dessus. (Une solution permanente — un
`Dockerfile` custom qui installe le paquet au build — peut être mise en
place plus tard si ce redémarrage devient fréquent.)

Puis créez le schéma et la table vectorielle :

```bash
docker exec -i data_pipeline-postgres-1 psql -U airflow -d airflow \
  < scripts/00_setup_pgvector.sql
```

Vérification :
```bash
docker exec -it data_pipeline-postgres-1 psql -U airflow -d airflow \
  -c "\dt rag.*"
```
→ Doit afficher `rag.document_chunks`.

## 4. Créer le rôle PostgreSQL restreint (sécurité)

Le backend ne doit jamais utiliser le compte `airflow` (superuser). On
crée un rôle en lecture seule, limité aux schémas `gold` et `rag` :

```bash
# Éditez d'abord le mot de passe dans le script (placeholder à changer)
docker exec -i data_pipeline-postgres-1 psql -U airflow -d airflow \
  < scripts/01_create_readonly_role.sql
```

Reportez le même mot de passe dans `.env` (`PG_PASSWORD`).

Et redonner l'accès aux utilisateurs sélectionnées afin de pouvoir ingérer des nouveaux documents
```sql
GRANT USAGE ON SCHEMA rag TO valisoa_chat_ro;

GRANT SELECT, INSERT, UPDATE, DELETE
ON TABLE rag.document_chunks
TO valisoa_chat_ro;

GRANT USAGE, SELECT, UPDATE
ON SEQUENCE rag.document_chunks_id_seq
TO valisoa_chat_ro;
```

## 5. Extraire et indexer les documents pour le RAG

**Étape A — Extraire les colonnes texte libre** de `validated.*` (elles
ne sont volontairement pas dans `gold.*` : pas de calcul dessus, juste
du contexte pour le RAG — commentaires équipements énergie, méthodologie
des simulations de prix) :

```bash
python -m scripts.extract_rag_sources --output ./docs
```

Vous pouvez aussi déposer manuellement dans `./docs` d'autres documents
`.md`/`.txt` utiles (mémoire, notes d'architecture, procédures qualité).

**Étape B — Indexer ces documents** (calcul des embeddings Mistral,
stockage dans `rag.document_chunks`) :

```bash
python -m scripts.ingest_documents --path ./docs
```

Vérification :
```bash
docker exec -it data_pipeline-postgres-1 psql -U airflow -d airflow \
  -c "SELECT source_file, COUNT(*) FROM rag.document_chunks GROUP BY source_file;"
```

À relancer (les deux étapes) après chaque nouvelle ingestion de données
Énergie/Prix pour garder le RAG à jour.

## 6. Lancer le serveur

```bash
uvicorn app.main:app --reload --port 3030
```

Le frontend (`valisoa-chat`, `.env` → `VITE_API_BASE_URL`) pointe par
défaut sur `http://localhost:8000` — gardez ce port sauf si vous
ajustez aussi la configuration frontend en conséquence.

## 7. Tests de bout en bout

```bash
curl http://localhost:8000/health
```

**Voie SQL — Production :**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Quel est le TRS moyen de l atelier Soufflage cette semaine ?"}'
```

**Voie SQL — Énergie :**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Quel est le coût énergétique total cette semaine ?"}'
```

**Voie SQL — Prix Marché :**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Compare les prix chez Carrefour et Leader Price"}'
```

**Voie RAG — Documentaire :**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Explique la méthodologie de simulation des prix"}'
```

---

## Architecture

```
Question
   │
   ▼
Classifieur d'intention (Mistral, décision SQL vs RAG)
   │
   ├── SQL ──► text_to_sql.py (génère SQL, contexte : schema_context.py)
   │             │
   │             ▼
   │           sql_guard.py (valide : SELECT only, schéma gold uniquement)
   │             │
   │             ▼
   │           query_executor.py (exécute avec timeout)
   │             │
   │             ▼
   │           response_formatter.py (Mistral choisit cartes/tableau/sparkline)
   │
   └── RAG ──► rag.py (recherche vectorielle pgvector + génération réponse)
                 (sources : commentaires équipements, méthodo prix, docs projet)

   ▼
ChatResponse (JSON) ──► Frontend React (AIResponse.jsx)
```

**Périmètre `gold.*` couvert par le text-to-SQL** (voir
`schema_context.py` pour le détail complet) :
- **Production** : `fact_production`, `fact_arrets`, `fact_rebuts`,
  `dim_machine`, `dim_produit`, `dim_motif_arret`
- **Énergie** : `fact_energie`, `dim_equipement_energie` (référentiel
  d'équipements électriques, **distinct** des machines de production)
- **Prix Marché** : `fact_prix_marche` (dépivoté par enseigne),
  `dim_enseigne`
- **Commune à tous les domaines** : `dim_temps`

---

## Notes de dépannage (rencontrées pendant la mise en place)

- **`ModuleNotFoundError: No module named 'app'`** en lançant un script
  directement (`python scripts/xxx.py`) → toujours exécuter avec `-m`
  depuis la racine `backend/` : `python -m scripts.xxx`
- **`No module named 'scripts/xxx.py'`** avec `-m` → syntaxe module,
  pas chemin de fichier : `scripts.xxx` (point, sans `.py`), pas
  `scripts/xxx.py`
- **`relation "rag.document_chunks" does not exist`** → l'extension
  pgvector et/ou le schéma `rag` n'ont pas été (re)créés depuis le
  dernier redémarrage du conteneur Postgres — reprendre le §3
- Sous Git Bash/MINGW64 (Windows), toujours mettre les chemins
  contenant des espaces entre guillemets (`"Y:\PROJET VALISOA 2026\..."`)

---

## Points de vigilance en production

- `MISTRAL_API_KEY` ne doit jamais être exposée côté frontend
- `sql_guard.py` est une défense en profondeur, pas une garantie
  absolue — le rôle Postgres restreint (§4) est le vrai rempart
- Le classifieur d'intention consomme un appel Mistral supplémentaire
  par question — à surveiller côté coût/latence si le volume grossit
- Pgvector installé à chaud (§3) ne persiste pas aux redémarrages du
  conteneur — prévoir un Dockerfile custom si ça devient gênant