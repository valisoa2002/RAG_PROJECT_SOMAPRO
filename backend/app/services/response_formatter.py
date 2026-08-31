"""
Transforme un résultat SQL brut (liste de lignes) en réponse structurée,
au format attendu par le frontend React (AIResponse.jsx : text, metrics,
sparkline, note, actions). Utilise Mistral pour rédiger le texte et
décider du format le plus pertinent selon la forme des données.
"""

import json
from mistralai import Mistral
from app.config import settings

# timeout_ms explicite : sans lui, un appel réseau qui ne répond
# jamais bloque le thread FastAPI indéfiniment (cf. app/config.py).
_client = Mistral(
    api_key=settings.mistral_api_key,
    timeout_ms=settings.mistral_timeout_seconds * 1000,
)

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

RÈGLE STRICTE SUR "sparkline.points" :
- CHAQUE élément du tableau "points" DOIT être un nombre (int ou float).
- JAMAIS de null, JAMAIS de valeur manquante dans ce tableau.
- Si une période (ex: un jour) n'a aucune donnée dans le résultat SQL,
  mets 0 à sa place plutôt que de l'omettre ou de mettre null — 0
  représente correctement "aucun événement ce jour-là".
- "sparkline" exige AU MOINS 2 points (2 périodes différentes). Si le
  résultat SQL ne contient qu'une seule ligne (une valeur unique, pas
  de série temporelle), utilise "metrics" à la place, jamais
  "sparkline" avec un seul point (un graphique à 1 point n'a aucun sens
  visuellement, cf. bug constaté en prod).
- "points" doit contenir UNE VALEUR PAR LIGNE/PÉRIODE du résultat SQL,
  PAS un résumé ni une moyenne globale. Si le résultat SQL contient 19
  lignes (ex: 19 jours), "points" doit contenir exactement 19 valeurs,
  une par jour, dans l'ordre chronologique — jamais un seul point
  agrégé même si ton texte d'analyse décrit une tendance ou une
  variation dans le temps.
"""


def _rebuild_sparkline_points_from_rows(data: dict, rows: list[dict]) -> dict:
    """
    Ne fait plus confiance au LLM pour recopier fidèlement des dizaines de
    valeurs numériques dans "sparkline.points" — tâche mécanique sujette à
    des pertes/résumés involontaires malgré des règles de prompt strictes
    (incident constaté en prod : 31 lignes SQL journalières mais un seul
    point renvoyé par le modèle, de façon non reproductible d'un appel à
    l'autre vu temperature=0.2).

    Si le résultat SQL a exactement 2 colonnes (le cas typique d'une
    série temporelle : une colonne période + une colonne valeur), on
    reconstruit "points" directement depuis "rows", dans l'ordre déjà
    trié par la requête SQL (ORDER BY date). Le LLM garde la main sur
    le choix du format (sparkline vs metrics vs table) et sur le texte,
    mais plus sur la retranscription des nombres eux-mêmes.
    """
    sparkline = data.get("sparkline")
    if not isinstance(sparkline, dict):
        return data

    if not rows or len(rows[0]) != 2:
        # Forme ambiguë (plus de 2 colonnes) : on ne peut pas deviner
        # sans risque quelle colonne est la valeur à tracer, on laisse
        # le tableau du LLM tel quel (déjà nettoyé par sanitize).
        return data

    value_col = list(rows[0].keys())[1]
    rebuilt_points = []
    for r in rows:
        v = r.get(value_col)
        # IMPORTANT : ne pas utiliser isinstance(v, (int, float)) — les
        # agrégats SQL (AVG, SUM sur une colonne NUMERIC) reviennent en
        # objets Decimal via psycopg2, PAS en float. isinstance exclut
        # Decimal, ce qui zérotait silencieusement toutes les valeurs
        # réelles (bug constaté en prod juste après ce correctif : 25
        # points cohérents en nombre, mais tous à 0). float(v) convertit
        # correctement Decimal, int, float ; échoue proprement sur None
        # ou tout type non numérique, qu'on retombe alors sur 0.0.
        try:
            rebuilt_points.append(float(v))
        except (TypeError, ValueError):
            rebuilt_points.append(0.0)

    sparkline["points"] = rebuilt_points
    return data


def _sanitize_formatted_response(data: dict) -> dict:
    """
    Filet de sécurité indépendant du prompt : le modèle peut malgré tout
    produire un JSON qui viole les règles ci-dessus (ex: null au milieu
    de sparkline.points, cf. incident constaté en prod — ValidationError
    Pydantic sur ChatResponse). On ne peut pas compter uniquement sur la
    discipline du LLM pour respecter un format strict, donc on nettoie
    explicitement avant que Pydantic ne valide la réponse.
    """
    sparkline = data.get("sparkline")
    if isinstance(sparkline, dict) and isinstance(sparkline.get("points"), list):
        sparkline["points"] = [
            p if isinstance(p, (int, float)) else 0
            for p in sparkline["points"]
        ]

        # Un graphique à 0 ou 1 point n'a pas de sens visuellement (cf.
        # bug constaté en prod : point isolé sans ligne, division par
        # zéro côté frontend sur points.length - 1). On retombe sur
        # "metrics" plutôt que de renvoyer un sparkline inexploitable.
        if len(sparkline["points"]) < 2:
            value = sparkline["points"][0] if sparkline["points"] else 0
            data["sparkline"] = None
            if not data.get("metrics"):
                data["metrics"] = [
                    {"label": sparkline.get("label", "Valeur"), "value": str(value), "trend": "neutral"}
                ]

    metrics = data.get("metrics")
    if isinstance(metrics, list):
        for m in metrics:
            if isinstance(m, dict) and m.get("trend") not in ("up", "down", "neutral"):
                m["trend"] = "neutral"

    return data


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
        # Mise en forme JSON à partir de données déjà calculées côté SQL :
        # pas de raisonnement complexe requis, le modèle léger suffit et
        # coupe un tiers de la latence de la voie SQL.
        model=settings.mistral_model_light,
        messages=[
            {"role": "system", "content": FORMAT_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    try:
        parsed = json.loads(response.choices[0].message.content)
        parsed = _rebuild_sparkline_points_from_rows(parsed, rows)
        return _sanitize_formatted_response(parsed)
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