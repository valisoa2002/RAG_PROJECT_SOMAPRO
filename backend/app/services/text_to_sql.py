"""
Voie 1 de l'architecture hybride : text-to-SQL.
Traduit une question en langage naturel en requête SQL sur gold.*,
via l'API Mistral, avec le contexte de schéma injecté dans le prompt
système. Le SQL généré passe toujours par sql_guard avant exécution.
"""

from mistralai import Mistral
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.services.schema_context import GOLD_SCHEMA_CONTEXT
from app.services.sql_guard import validate_sql, SQLValidationError

# timeout_ms explicite : sans lui, un appel réseau qui ne répond
# jamais bloque le thread FastAPI indéfiniment (cf. app/config.py).
_client = Mistral(
    api_key=settings.mistral_api_key,
    timeout_ms=settings.mistral_timeout_seconds * 1000,
)

SQL_SYSTEM_PROMPT = f"""Tu es un générateur de requêtes SQL PostgreSQL en lecture seule,
pour un système de pilotage de production industrielle.

{GOLD_SCHEMA_CONTEXT}

RÈGLES STRICTES :
- Génère UNIQUEMENT une requête SELECT, jamais de modification de données.
- N'accède JAMAIS à un schéma autre que "gold".
- Si la question est ambiguë sur la période, utilise les 7 derniers jours
  avec données réelles (pas MAX(dim_temps.date) qui peut être dans le futur).
- Utilise toujours les alias de table courts et explicites.
- Réponds UNIQUEMENT avec la requête SQL, sans explication, sans balise
  markdown, sans point-virgule final.
"""


class SQLGenerationError(Exception):
    pass


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=1, max=4))
def _call_mistral_for_sql(question: str) -> str:
    response = _client.chat.complete(
        model=settings.mistral_model_sql,
        messages=[
            {"role": "system", "content": SQL_SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        temperature=0.0,  # déterministe : on ne veut pas de créativité sur du SQL
    )
    return response.choices[0].message.content.strip()


def generate_and_validate_sql(question: str) -> str:
    """
    Génère une requête SQL pour la question donnée, la valide, et retourne
    le SQL sécurisé prêt à exécuter. Lève SQLGenerationError en cas d'échec
    de génération ou SQLValidationError en cas de requête dangereuse.
    """
    raw_sql = _call_mistral_for_sql(question)

    # Nettoyage défensif : le modèle ajoute parfois des balises markdown
    # malgré la consigne de ne pas le faire.
    cleaned = raw_sql.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("sql\n", "", 1) if cleaned.lower().startswith("sql") else cleaned

    if not cleaned:
        raise SQLGenerationError("Le modèle n'a retourné aucune requête SQL.")

    try:
        return validate_sql(cleaned, max_rows=settings.sql_max_rows)
    except SQLValidationError as e:
        raise SQLGenerationError(f"SQL généré rejeté par le validateur : {e}") from e