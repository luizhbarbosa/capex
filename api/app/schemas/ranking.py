"""Schemas Pydantic das rotas de ranking e empresas."""

from pydantic import BaseModel


class SetorRanking(BaseModel):
    setor_id: int
    setor: str
    capex: str
    intensidade: float | None
    variacao: float | None
    tendencia: str
    empresas: int
    empresas_fora: int


class RankingArea(BaseModel):
    area: str
    setores: list[SetorRanking]


class EmpresaSetor(BaseModel):
    cnpj: str
    nome: str
    capex: str | None
    intensidade: float | None
    uf: str | None
    origem_uf: str
    situacao: str
    fonte: str
