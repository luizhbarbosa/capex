"""Schemas Pydantic das rotas gerais da API."""

from datetime import datetime

from pydantic import BaseModel


class Status(BaseModel):
    ano_referencia: int
    ano_base: int
    atualizado_em: datetime
    fonte: str


class Area(BaseModel):
    id: int
    nome: str
