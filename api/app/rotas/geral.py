"""Rotas de status da coleta e listagem de áreas."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.engine import Connection

from app.banco import get_conn
from app.repositorios import consultas
from app.schemas.geral import Area, Status


router = APIRouter(prefix="/api")

FONTE_PADRAO = "CVM - DFP"


@router.get("/status", response_model=Status)
def status(conn: Connection = Depends(get_conn)) -> Status:
    execucoes = consultas.ultima_execucao(conn)
    if not execucoes or execucoes[0].get("ano_referencia") is None:
        raise HTTPException(status_code=503, detail="Sem dados carregados")

    execucao = execucoes[0]
    ano_referencia = int(execucao["ano_referencia"])
    return Status(
        ano_referencia=ano_referencia,
        ano_base=ano_referencia - 2,
        atualizado_em=execucao["fim"],
        fonte=FONTE_PADRAO,
    )


@router.get("/areas", response_model=list[Area])
def areas(conn: Connection = Depends(get_conn)) -> list[Area]:
    return [Area(**linha) for linha in consultas.listar_areas(conn)]
