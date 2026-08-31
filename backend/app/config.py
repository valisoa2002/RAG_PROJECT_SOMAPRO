from pydantic import field_validator
from pydantic_settings import BaseSettings

# Comptes qu'on refuse catégoriquement de voir utilisés par le backend
# applicatif : ce sont des comptes superuser / d'infrastructure, jamais
# le rôle en lecture seule attendu (voir README §4, valisoa_chat_ro).
FORBIDDEN_PG_USERS = {"airflow", "postgres"}


class Settings(BaseSettings):
    pg_host: str = "127.0.0.1"
    pg_port: int = 5434
    # Pas de valeur par défaut : si .env n'est pas chargé ou qu'une
    # variable manque, on veut un échec explicite au démarrage plutôt
    # qu'une connexion silencieuse avec un compte superuser.
    pg_user: str
    pg_password: str
    pg_dbname: str

    mistral_api_key: str
    mistral_model_sql: str = "mistral-large-latest"
    mistral_model_chat: str = "mistral-large-latest"
    mistral_model_embed: str = "mistral-embed"
    # Modèle léger pour les tâches triviales (classification binaire,
    # mise en forme JSON) qui n'ont pas besoin de la puissance du modèle
    # "large" : réduit fortement la latence bout-en-bout, qui aujourd'hui
    # enchaîne 3 appels séquentiels sur le modèle large pour une seule
    # question (classification -> génération SQL -> formatage).
    mistral_model_light: str = "mistral-small-latest"

    sql_max_rows: int = 500
    sql_timeout_seconds: int = 10
    # Timeout des appels à l'API Mistral (tous services confondus). Sans
    # cette limite, le client mistralai n'a AUCUN timeout par défaut : un
    # appel réseau qui ne répond jamais bloque le thread FastAPI
    # indéfiniment (constaté : endpoint /api/chat qui "tourne sans fin"
    # dans Swagger UI, sans jamais lever d'exception ni déclencher notre
    # gestion SDKError dans chat.py). 30s couvre confortablement les
    # prompts volumineux (ex: schema_context.py) sur mistral-large-latest.
    mistral_timeout_seconds: int = 30

    class Config:
        env_file = ".env"

    @field_validator("pg_user")
    @classmethod
    def reject_superuser_accounts(cls, v: str) -> str:
        if v.strip().lower() in FORBIDDEN_PG_USERS:
            raise ValueError(
                f"PG_USER='{v}' est un compte superuser/infra interdit pour "
                f"le backend applicatif. Utilisez le rôle restreint "
                f"'valisoa_chat_ro' (voir README §4)."
            )
        return v

    @field_validator("mistral_api_key")
    @classmethod
    def require_non_empty_api_key(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("MISTRAL_API_KEY est vide ou manquante dans .env.")
        return v

    @property
    def pg_conn_str(self) -> str:
        return (
            f"postgresql+psycopg2://{self.pg_user}:{self.pg_password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_dbname}"
        )


settings = Settings()