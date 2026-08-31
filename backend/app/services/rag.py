"""
Voie 2 de l'architecture hybride : RAG (Retrieval-Augmented Generation).
Recherche les passages de documentation les plus pertinents pour la
question, puis génère une réponse basée sur ces passages plutôt que sur
la connaissance générale du modèle.
"""

from sqlalchemy import create_engine, text
from mistralai import Mistral

from app.config import settings
from app.services.embeddings import embed_text

_engine = create_engine(settings.pg_conn_str)
# timeout_ms explicite : sans lui, un appel réseau qui ne répond
# jamais bloque le thread FastAPI indéfiniment (cf. app/config.py).
_client = Mistral(
    api_key=settings.mistral_api_key,
    timeout_ms=settings.mistral_timeout_seconds * 1000,
)

RAG_SYSTEM_PROMPT = """Tu es l'assistant documentaire du projet VALISOA
(plateforme de pilotage de la performance industrielle).

Réponds à la question de l'utilisateur en te basant UNIQUEMENT sur les
extraits de documentation fournis ci-dessous. Si les extraits ne
permettent pas de répondre, dis-le clairement plutôt que d'inventer une
réponse.

Cite implicitement tes sources en mentionnant de quel document/section
vient l'information quand c'est pertinent, sans être lourd.
"""


def retrieve_relevant_chunks(question: str, top_k: int = 5) -> list[dict]:
    """Recherche les chunks de documentation les plus proches sémantiquement."""
    query_embedding = embed_text(question)

    with _engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT source_file, content,
                       1 - (embedding <=> CAST(:qe AS vector)) AS similarity
                FROM rag.document_chunks
                ORDER BY embedding <=> CAST(:qe AS vector)
                LIMIT :k
            """),
            {"qe": str(query_embedding), "k": top_k},
        ).fetchall()

    return [
        {"source": r[0], "content": r[1], "similarity": float(r[2])}
        for r in rows
    ]


def generate_rag_answer(question: str) -> dict:
    """
    Recherche les passages pertinents et génère une réponse basée dessus.
    Retourne la réponse texte + les sources utilisées (pour affichage
    de traçabilité côté frontend).
    """
    chunks = retrieve_relevant_chunks(question)

    if not chunks:
        return {
            "text": "Je n'ai trouvé aucun document pertinent pour répondre à cette question.",
            "sources": [],
        }

    context = "\n\n---\n\n".join(
        f"[Source: {c['source']}]\n{c['content']}" for c in chunks
    )

    response = _client.chat.complete(
        model=settings.mistral_model_chat,
        messages=[
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"EXTRAITS DE DOCUMENTATION :\n\n{context}\n\nQUESTION : {question}",
            },
        ],
        temperature=0.3,
    )

    return {
        "text": response.choices[0].message.content.strip(),
        "sources": [{"file": c["source"], "similarity": round(c["similarity"], 3)} for c in chunks],
    }