"""
Point d'entrée unique du chat : reçoit une question, la classe, la route
vers text-to-SQL ou RAG, et retourne une réponse structurée.
"""

import logging
from fastapi import APIRouter, HTTPException

from app.models.chat import ChatRequest, ChatResponse
from app.services.intent_classifier import classify_intent
from app.services.text_to_sql import generate_and_validate_sql, SQLGenerationError
from app.services.sql_guard import SQLValidationError
from app.db.query_executor import execute_readonly_query
from app.services.response_formatter import format_sql_result
from app.services.rag import generate_rag_answer

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="La question ne peut pas être vide.")

    intent = classify_intent(question)
    logger.info("Question classée '%s' : %s", intent, question)

    if intent == "RAG":
        result = generate_rag_answer(question)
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

    try:
        rows = execute_readonly_query(sql)
    except Exception as e:
        logger.error("Échec exécution SQL '%s' : %s", sql, e)
        return ChatResponse(
            text="Une erreur est survenue lors de l'accès aux données. Réessayez ou reformulez votre question."
        )

    formatted = format_sql_result(question, sql, rows)
    return ChatResponse(**formatted, debug_sql=sql)
