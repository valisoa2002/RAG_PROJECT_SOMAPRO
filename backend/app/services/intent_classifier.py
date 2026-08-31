"""
Détermine si une question doit être traitée par la voie quantitative
(text-to-SQL sur gold.*) ou la voie documentaire (RAG sur la doc projet).

Approche volontairement simple (LLM léger, un seul appel, décision
binaire) plutôt qu'un modèle de classification dédié — largement
suffisant pour ce volume de trafic et cette distinction assez nette
entre "donne-moi un chiffre" et "explique-moi/résume-moi".
"""

from mistralai import Mistral
from app.config import settings

# timeout_ms explicite : sans lui, un appel réseau qui ne répond
# jamais bloque le thread FastAPI indéfiniment (cf. app/config.py).
_client = Mistral(
    api_key=settings.mistral_api_key,
    timeout_ms=settings.mistral_timeout_seconds * 1000,
)

CLASSIFIER_PROMPT = """Tu classes une question utilisateur en une seule catégorie :

- "SQL" : la question porte sur des données chiffrées de production
  (TRS, quantités, arrêts, rebuts, comparaisons entre machines/ateliers/
  produits, évolutions dans le temps). Elle a une réponse précise
  calculable depuis une base de données.

- "RAG" : la question porte sur une explication, une définition, une
  méthodologie, une procédure, un "pourquoi", ou demande un résumé du
  projet/de sa documentation. Elle n'a pas une réponse chiffrée directe.

Réponds UNIQUEMENT par "SQL" ou "RAG", rien d'autre.

Question : {question}
"""


def classify_intent(question: str) -> str:
    response = _client.chat.complete(
        # RETOUR au modèle large (2026-08) : le modèle léger
        # (mistral-small-latest) a été testé en conditions réelles pour
        # optimiser la latence, mais s'est montré peu fiable sur cette
        # tâche malgré son apparente simplicité — ex: "Quelles sont les
        # pannes machines les plus fréquentes le mois de juin?" classée
        # à tort en RAG au lieu de SQL, de façon reproductible. Une
        # mauvaise classification fait échouer toute la réponse quelle
        # que soit la qualité des étapes suivantes : la fiabilité de
        # l'aiguillage prime sur le gain de latence à cette étape.
        model=settings.mistral_model_chat,
        messages=[
            {"role": "user", "content": CLASSIFIER_PROMPT.format(question=question)}
        ],
        temperature=0.0,
        max_tokens=5,
    )
    label = response.choices[0].message.content.strip().upper()
    return "RAG" if "RAG" in label else "SQL"