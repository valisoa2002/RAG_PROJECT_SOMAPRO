from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    pg_host: str = "127.0.0.1"
    pg_port: int = 5434
    pg_user: str = "airflow"
    pg_password: str = "airflow"
    pg_dbname: str = "airflow"

    mistral_api_key: str = ""
    mistral_model_sql: str = "mistral-large-latest"
    mistral_model_chat: str = "mistral-large-latest"
    mistral_model_embed: str = "mistral-embed"

    sql_max_rows: int = 500
    sql_timeout_seconds: int = 10

    class Config:
        env_file = ".env"

    @property
    def pg_conn_str(self) -> str:
        return (
            f"postgresql+psycopg2://{self.pg_user}:{self.pg_password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_dbname}"
        )


settings = Settings()
