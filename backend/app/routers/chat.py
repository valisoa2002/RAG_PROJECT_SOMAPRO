"""
Point d'entrée unique du chat : reçoit une question, la classe, la route
vers text-to-SQL ou RAG, et retourne une réponse structurée.
"""

import logging
from fastapi import APIRouter, HTTPException
from mistralai.models import SDKError

from app.models.chat import ChatRequest, ChatResponse
from app.services.intent_classifier import classify_intent
from app.services.text_to_sql import generate_and_validate_sql, SQLGenerationError
from app.services.sql_guard import SQLValidationError
from app.db.query_executor import execute_readonly_query
from app.services.response_formatter import format_sql_result
from app.services.rag import generate_rag_answer

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/chat", tags=["chat"])

# Message générique renvoyé pour toute panne de l'API Mistral (indisponibilité
# temporaire, timeout, quota...) : ce sont des pannes tierces hors de notre
# contrôle, l'utilisateur ne doit jamais voir de stack trace ni de 500 brut.
_MISTRAL_UNAVAILABLE_MESSAGE = (
    "Le service d'IA est momentanément indisponible. Veuillez réessayer "
    "dans quelques instants."
)


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="La question ne peut pas être vide.")

    try:
        intent = classify_intent(question)
    except SDKError as e:
        logger.error("Échec appel Mistral (classification) pour '%s' : %s", question, e)
        return ChatResponse(text=_MISTRAL_UNAVAILABLE_MESSAGE)

    logger.info("Question classée '%s' : %s", intent, question)

    if intent == "RAG":
        try:
            result = generate_rag_answer(question)
        except SDKError as e:
            logger.error("Échec appel Mistral (RAG) pour '%s' : %s", question, e)
            return ChatResponse(text=_MISTRAL_UNAVAILABLE_MESSAGE)
        return ChatResponse(
            text=result["text"],
            sources=result["sources"],
        )

    # Voie SQL
    try:
        sql = generate_and_validate_sql(question)
    except (SQLGenerationError, SQLValidationError) as e:
        logger.warning("Échec génération SQL pour '%s' : %s", question, e)
        return ChatResponse(
            text=(
                "Je n'ai pas réussi à traduire cette question en requête sur "
                "les données de production. Pouvez-vous reformuler, par exemple "
                "en précisant l'atelier, la machine ou la période concernée ?"
            )
        )
    except SDKError as e:
        logger.error("Échec appel Mistral (génération SQL) pour '%s' : %s", question, e)
        return ChatResponse(text=_MISTRAL_UNAVAILABLE_MESSAGE)

    try:
        rows = execute_readonly_query(sql)
    except Exception as e:
        logger.error("Échec exécution SQL '%s' : %s", sql, e)
        return ChatResponse(
            text="Une erreur est survenue lors de l'accès aux données. Réessayez ou reformulez votre question."
        )

    try:
        formatted = format_sql_result(question, sql, rows)
    except SDKError as e:
        logger.error("Échec appel Mistral (formatage) pour '%s' : %s", question, e)
        # Filet de secours : on a déjà les données, on les renvoie brutes
        # plutôt que de perdre tout le travail fait jusqu'ici.
        return ChatResponse(
            text=f"{len(rows)} résultat(s) trouvé(s), mais la mise en forme a échoué.",
            table={"columns": list(rows[0].keys()), "rows": [list(r.values()) for r in rows[:50]]} if rows else None,
            debug_sql=sql,
        )

    return ChatResponse(**formatted, debug_sql=sql)