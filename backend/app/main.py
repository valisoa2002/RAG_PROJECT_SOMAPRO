from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import chat

app = FastAPI(
    title="VALISOA — API Intelligence Conversationnelle",
    description="Backend hybride text-to-SQL + RAG sur le Data Warehouse VALISOA",
    version="0.1.0",
)

# À restreindre au domaine réel du frontend en production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok"}
