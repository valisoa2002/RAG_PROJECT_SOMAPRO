"""
Validation de sécurité sur le SQL généré par le LLM, avant exécution.
Défense en profondeur : même si le prompt système interdit les requêtes
dangereuses, on ne fait jamais confiance au LLM seul pour ça.
"""

import re
import sqlparse

FORBIDDEN_KEYWORDS = {
    "insert", "update", "delete", "drop", "alter", "truncate",
    "create", "grant", "revoke", "execute", "call", "merge",
    "copy", "vacuum", "reindex", "comment",
}

ALLOWED_SCHEMAS = {"gold"}


class SQLValidationError(Exception):
    pass


def validate_sql(raw_sql: str, max_rows: int) -> str:
    """
    Valide une requête SQL générée par le LLM et retourne une version
    sécurisée (avec LIMIT forcé). Lève SQLValidationError si la requête
    est jugée dangereuse ou hors périmètre.
    """
    sql = raw_sql.strip().rstrip(";")

    if not sql:
        raise SQLValidationError("Requête SQL vide.")

    parsed = sqlparse.parse(sql)
    if len(parsed) != 1:
        raise SQLValidationError(
            "Une seule instruction SQL est autorisée par requête."
        )

    statement = parsed[0]
    stmt_type = statement.get_type()
    if stmt_type != "SELECT":
        raise SQLValidationError(
            f"Seules les requêtes SELECT sont autorisées (reçu: {stmt_type})."
        )

    lowered = sql.lower()
    for kw in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{kw}\b", lowered):
            raise SQLValidationError(
                f"Mot-clé interdit détecté dans la requête : '{kw}'."
            )

    # Vérifie que seules des tables du schéma gold sont référencées
    # (heuristique simple : cherche les motifs schema.table)
    table_refs = re.findall(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\.[a-zA-Z_][a-zA-Z0-9_]*\b", sql)
    for schema_ref in table_refs:
        if schema_ref.lower() not in ALLOWED_SCHEMAS and schema_ref.lower() not in (
            "gold",
        ):
            # Autorise aussi les alias de table (ex: fp.machine_key), donc on ne
            # bloque que si ça ressemble explicitement à un autre schéma connu
            if schema_ref.lower() in {"staging", "validated", "quarantine", "quality", "public"}:
                raise SQLValidationError(
                    f"Accès au schéma '{schema_ref}' non autorisé. "
                    f"Seul le schéma 'gold' est accessible."
                )

    # Force une limite de lignes si absente
    if "limit" not in lowered:
        sql = f"{sql}\nLIMIT {max_rows}"

    return sql
