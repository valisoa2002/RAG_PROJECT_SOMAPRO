"""
Génération d'embeddings via l'API Mistral (mistral-embed), utilisée pour
l'ingestion de documents (RAG) et pour transformer une question utilisateur
en vecteur de recherche.
"""

from mistralai import Mistral
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings

# timeout_ms explicite : sans lui, un appel réseau qui ne répond
# jamais bloque le thread FastAPI indéfiniment (cf. app/config.py).
_client = Mistral(
    api_key=settings.mistral_api_key,
    timeout_ms=settings.mistral_timeout_seconds * 1000,
)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def embed_text(text: str) -> list[float]:
    """Retourne le vecteur d'embedding (1024 dimensions) d'un texte."""
    response = _client.embeddings.create(
        model=settings.mistral_model_embed,
        inputs=[text],
    )
    return response.data[0].embedding


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def embed_batch(texts: list[str]) -> list[list[float]]:
    """Version batch, pour l'ingestion de nombreux chunks en une fois."""
    response = _client.embeddings.create(
        model=settings.mistral_model_embed,
        inputs=texts,
    )
    return [d.embedding for d in response.data]