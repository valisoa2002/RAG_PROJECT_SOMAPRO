"""
Script d'ingestion : lit les documents du projet (mémoire, docs
d'architecture, notes de projet) et les indexe dans rag.document_chunks.

Usage :
    python scripts/ingest_documents.py --path ./docs

À relancer à chaque fois que la documentation projet est mise à jour
(le mémoire final, par exemple, une fois rédigé).
"""

import argparse
from pathlib import Path

from sqlalchemy import create_engine, text

from app.config import settings
from app.services.chunking import chunk_text
from app.services.embeddings import embed_batch

SUPPORTED_EXTENSIONS = {".md", ".txt"}


def ingest_file(engine, filepath: Path) -> int:
    content = filepath.read_text(encoding="utf-8")
    chunks = chunk_text(content)
    if not chunks:
        return 0

    embeddings = embed_batch(chunks)

    with engine.begin() as conn:
        # Nettoie les anciens chunks de ce fichier avant réinsertion
        # (évite les doublons si le fichier a été modifié et réingéré)
        conn.execute(
            text("DELETE FROM rag.document_chunks WHERE source_file = :f"),
            {"f": str(filepath)},
        )
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            conn.execute(
                text("""
                    INSERT INTO rag.document_chunks
                        (source_file, chunk_index, content, embedding)
                    VALUES (:f, :i, :c, :e)
                """),
                {"f": str(filepath), "i": i, "c": chunk, "e": str(embedding)},
            )

    return len(chunks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", required=True, help="Dossier de documents à ingérer")
    args = parser.parse_args()

    engine = create_engine(settings.pg_conn_str)
    root = Path(args.path)

    files = [
        f for f in root.rglob("*")
        if f.is_file() and f.suffix.lower() in SUPPORTED_EXTENSIONS
    ]

    print(f"{len(files)} fichier(s) trouvé(s) dans {root}")

    total_chunks = 0
    for f in files:
        n = ingest_file(engine, f)
        total_chunks += n
        print(f"  ✓ {f.name} — {n} chunk(s)")

    print(f"\nTerminé : {total_chunks} chunks indexés au total.")


if __name__ == "__main__":
    main()
