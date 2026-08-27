"""
Transforme un résultat SQL brut (liste de lignes) en réponse structurée,
au format attendu par le frontend React (AIResponse.jsx : text, metrics,
sparkline, note, actions). Utilise Mistral pour rédiger le texte et
décider du format le plus pertinent selon la forme des données.
"""

import json
from mistralai import Mistral
from app.config import settings

_client = Mistral(api_key=settings.mistral_api_key)

FORMAT_SYSTEM_PROMPT = """Tu transformes un résultat de requête SQL en
réponse structurée pour un tableau de bord industriel.

Retourne UNIQUEMENT un objet JSON valide avec cette forme exacte :
{
  "text": "phrase d'introduction courte résumant le résultat",
  "metrics": [{"label": "...", "value": "...", "trend": "up|down|neutral"}] ou null,
  "sparkline": {"label": "...", "points": [nombre, nombre, ...]} ou null,
  "table": {"columns": ["..."], "rows": [["...", "..."]]} ou null,
  "note": "phrase d'analyse complémentaire ou observation" ou null,
  "actions": ["question de suivi 1", "question de suivi 2"] ou null
}

RÈGLES DE CHOIX DE FORMAT :
- 1 à 4 valeurs numériques isolées -> "metrics" (cartes)
- Une série temporelle (plusieurs dates avec une valeur) -> "sparkline"
- Plusieurs lignes avec plusieurs colonnes (comparaison structurée,
  >4 lignes) -> "table"
- Ne remplis que les champs pertinents, les autres doivent être null.
- "actions" : propose 1 à 2 questions de suivi naturelles et utiles.
- Ne retourne QUE le JSON, sans texte avant/après, sans balise markdown.
"""


def format_sql_result(question: str, sql: str, rows: list[dict]) -> dict:
    """
    Prend le résultat SQL brut et retourne un objet de réponse structuré
    prêt à être renvoyé au frontend.
    """
    if not rows:
        return {
            "text": "Aucune donnée trouvée pour cette question sur la période concernée.",
            "metrics": None,
            "sparkline": None,
            "table": None,
            "note": None,
            "actions": None,
        }

    # Limite la taille envoyée au LLM pour le formatage (pas besoin de
    # milliers de lignes pour décider du format et rédiger une synthèse)
    sample = rows[:50]

    user_content = (
        f"Question posée : {question}\n\n"
        f"Requête SQL exécutée : {sql}\n\n"
        f"Résultat ({len(rows)} ligne(s) au total, échantillon ci-dessous) :\n"
        f"{json.dumps(sample, default=str, ensure_ascii=False)}"
    )

    response = _client.chat.complete(
        model=settings.mistral_model_chat,
        messages=[
            {"role": "system", "content": FORMAT_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    try:
        return json.loads(response.choices[0].message.content)
    except json.JSONDecodeError:
        # Filet de sécurité : si le JSON est malformé, on retombe sur du
        # texte brut plutôt que de faire planter la réponse à l'utilisateur.
        return {
            "text": f"{len(rows)} résultat(s) trouvé(s), mais la mise en forme a échoué.",
            "metrics": None,
            "sparkline": None,
            "table": {"columns": list(rows[0].keys()), "rows": [list(r.values()) for r in sample]},
            "note": None,
            "actions": None,
        }
