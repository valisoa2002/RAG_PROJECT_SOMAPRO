-- Crée le rôle applicatif restreint utilisé par le backend VALISOA.
-- Le backend ne doit JAMAIS se connecter avec le compte "airflow"
-- (superuser) : voir README §4 et app/config.py (qui refuse explicitement
-- PG_USER=airflow / postgres).
--
-- Usage :
--   1. Changez le placeholder de mot de passe ci-dessous.
--   2. docker exec -i data_pipeline-postgres-1 psql -U airflow -d airflow \
--        < scripts/01_create_readonly_role.sql
--   3. Reportez le mot de passe choisi dans .env (PG_USER=valisoa_chat_ro).

-- Le mot de passe est fourni en dur ici car psql ne supporte pas les
-- variables d'environnement dans CREATE ROLE. CHANGEZ CE PLACEHOLDER
-- avant exécution, puis ne laissez pas ce fichier avec un mot de passe
-- réel commité dans git.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'valisoa_chat_ro') THEN
        CREATE ROLE valisoa_chat_ro WITH LOGIN PASSWORD 'admin2026';
    END IF;
END
$$;

-- Connexion autorisée uniquement à la base "airflow" (celle du pipeline).
GRANT CONNECT ON DATABASE airflow TO valisoa_chat_ro;

-- Accès en lecture seule au schéma "gold" (résultats dbt exposés au chat).
GRANT USAGE ON SCHEMA gold TO valisoa_chat_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA gold TO valisoa_chat_ro;
-- Les tables gold sont recréées à chaque run dbt : on s'assure que les
-- nouvelles tables futures héritent aussi du SELECT automatiquement.
ALTER DEFAULT PRIVILEGES IN SCHEMA gold
    GRANT SELECT ON TABLES TO valisoa_chat_ro;

-- Accès en lecture seule au schéma "rag" (chunks + embeddings pour le RAG).
GRANT USAGE ON SCHEMA rag TO valisoa_chat_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA rag TO valisoa_chat_ro;
ALTER DEFAULT PRIVILEGES IN SCHEMA rag
    GRANT SELECT ON TABLES TO valisoa_chat_ro;

-- Garde-fou supplémentaire : aucun privilège d'écriture, aucune création
-- d'objet, même par accident. On révoque explicitement pour documenter
-- l'intention (les GRANT ci-dessus n'accordent déjà que SELECT).
REVOKE CREATE ON SCHEMA gold FROM valisoa_chat_ro;
REVOKE CREATE ON SCHEMA rag FROM valisoa_chat_ro;

-- Le rôle n'a accès à aucun autre schéma (public, information_schema mis
-- à part, qui reste lisible par défaut sous Postgres et ne contient pas
-- de données sensibles).

-- Limite de sécurité applicative : borne le temps max qu'une requête de
-- ce rôle peut tourner côté serveur, en complément de SQL_TIMEOUT_SECONDS
-- déjà imposé par app/db/query_executor.py.
ALTER ROLE valisoa_chat_ro SET statement_timeout = '15s';