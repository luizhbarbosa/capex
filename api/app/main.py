"""Aplicação FastAPI do monitoramento de CAPEX."""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.rotas.geral import router as geral_router
from app.rotas.ranking import router as ranking_router


def _origens_permitidas() -> list[str]:
    valor = os.getenv("API_ORIGENS", "http://localhost:5173")
    return [origem.strip() for origem in valor.split(",") if origem.strip()]


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origens_permitidas(),
    allow_methods=["GET"],
    allow_headers=[],
)
app.include_router(geral_router)
app.include_router(ranking_router)


@app.get("/saude")
def saude() -> dict[str, str]:
    return {"status": "ok"}
