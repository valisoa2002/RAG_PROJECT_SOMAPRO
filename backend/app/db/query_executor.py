"""
Exécution de requêtes SQL déjà validées par sql_guard, avec timeout
PostgreSQL natif (statement_timeout) plutôt qu'un timeout applicatif
fragile.
"""

from sqlalchemy import create_engine, text
from app.config import settings

_engine = create_engine(settings.pg_conn_str, pool_pre_ping=True)


def execute_readonly_query(sql: str) -> list[dict]:
    """
    Exécute une requête SQL déjà validée (SELECT uniquement) et retourne
    les résultats sous forme de liste de dictionnaires.
    """
    timeout_ms = settings.sql_timeout_seconds * 1000

    with _engine.connect() as conn:
        conn.execute(text(f"SET LOCAL statement_timeout = {timeout_ms}"))
        result = conn.execute(text(sql))
        columns = result.keys()
        rows = [dict(zip(columns, row)) for row in result.fetchall()]

    return rows
