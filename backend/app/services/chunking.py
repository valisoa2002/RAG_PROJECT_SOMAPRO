"""
Découpage naïf de texte en chunks pour l'ingestion RAG, avec chevauchement
pour ne pas couper le contexte au milieu d'une idée. Suffisant pour du
Markdown/texte de documentation ; à affiner si vous ingérez des PDF/docx
avec mise en page complexe (dans ce cas, découper par section/titre plutôt
que par nombre de caractères brut).
"""


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    """Découpe un texte en chunks de chunk_size caractères, avec overlap."""
    text = text.strip()
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk.strip())
        start += chunk_size - overlap

    return [c for c in chunks if c]
