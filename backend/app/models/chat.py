from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str
    conversation_id: str | None = None


class MetricItem(BaseModel):
    label: str
    value: str
    trend: str = "neutral"


class SparklineData(BaseModel):
    label: str
    points: list[float]


class TableData(BaseModel):
    columns: list[str]
    rows: list[list]


class ChatResponse(BaseModel):
    role: str = "assistant"
    text: str | None = None
    metrics: list[MetricItem] | None = None
    sparkline: SparklineData | None = None
    table: TableData | None = None
    note: str | None = None
    actions: list[str] | None = None
    sources: list[dict] | None = None  # présent uniquement pour les réponses RAG
    debug_sql: str | None = None       # requête SQL générée, utile en dev
