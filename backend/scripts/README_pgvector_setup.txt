MODIFICATION À APPLIQUER SUR docker-compose.yaml
==================================================

Remplacez uniquement l'image du service postgres :

    AVANT :
        postgres:
            image: postgres:15

    APRÈS :
        postgres:
            image: pgvector/pgvector:pg15

C'est un remplacement à coût nul : pgvector/pgvector:pg15 EST l'image
officielle postgres:15, avec l'extension pgvector pré-compilée en plus.
Aucune autre configuration ne change (volumes, credentials, port 5434
déjà en place restent identiques).

Après ce changement :
    docker compose up -d --force-recreate postgres

Puis exécutez scripts/00_setup_pgvector.sql une seule fois pour créer
le schéma rag.* :
    docker exec -it data_pipeline-postgres-1 psql -U airflow -d airflow \
        -f /chemin/vers/00_setup_pgvector.sql

(ou copiez-collez le contenu du fichier directement dans une session psql)
