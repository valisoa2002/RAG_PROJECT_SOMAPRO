-- À exécuter une seule fois sur la base "airflow" (même Postgres que le
-- pipeline dbt), pour activer le stockage vectoriel nécessaire au RAG.
--
-- docker exec -it data_pipeline-postgres-1 psql -U airflow -d airflow -f /chemin/vers/ce/fichier
-- (ou coller le contenu directement dans psql)

CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS rag;

-- Table des chunks de documents indexés (mémoire, docs projet, procédures,
-- commentaires dbt) avec leur embedding Mistral (1024 dimensions pour
-- mistral-embed).
CREATE TABLE IF NOT EXISTS rag.document_chunks (
    id              SERIAL PRIMARY KEY,
    source_file     TEXT NOT NULL,
    chunk_index     INTEGER NOT NULL,
    content         TEXT NOT NULL,
    embedding       VECTOR(1024) NOT NULL,
    metadata        JSONB DEFAULT '{}',
    ingested_at     TIMESTAMP DEFAULT NOW(),
    UNIQUE (source_file, chunk_index)
);

-- Index approximatif pour la recherche de similarité (rapide même sur
-- de gros volumes de chunks). À reconstruire (REINDEX) après un ajout
-- massif de documents pour rester performant.
CREATE INDEX IF NOT EXISTS idx_document_chunks_embedding
    ON rag.document_chunks
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);
