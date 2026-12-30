"""Rotas de ranking por área e empresas por setor."""

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.engine import Connection

from app.banco import get_conn
from app.repositorios import consultas
from app.schemas.ranking import EmpresaSetor, RankingArea, SetorRanking
from app.servicos import ranking as servico_ranking


router = APIRouter(prefix="/api")

DUAS_CASAS = Decimal("0.01")
ZERO = Decimal("0")


def _ano_referencia(conn: Connection) -> int:
    execucoes = consultas.ultima_execucao(conn)
    if not execucoes or execucoes[0].get("ano_referencia") is None:
        raise HTTPException(status_code=503, detail="Sem dados carregados")
    return int(execucoes[0]["ano_referencia"])


def _formatar_dinheiro(valor: Decimal | None) -> str | None:
    if valor is None:
        return None
    numero = valor if isinstance(valor, Decimal) else Decimal(str(valor))
    return str(numero.quantize(DUAS_CASAS, rounding=ROUND_HALF_UP))


def _como_float(valor: Decimal | None) -> float | None:
    if valor is None:
        return None
    return float(valor)


@router.get("/areas/{area_id}/ranking", response_model=RankingArea)
def ranking_area(area_id: int, conn: Connection = Depends(get_conn)) -> RankingArea:
    ano_n = _ano_referencia(conn)
    area = next(
        (item for item in consultas.listar_areas(conn) if item["id"] == area_id),
        None,
    )
    if area is None:
        raise HTTPException(status_code=404, detail="Área não encontrada")

    setores = consultas.setores_da_area(conn, area_id)
    fator_ipca = servico_ranking.fator(consultas.ipca(conn), ano_n)

    resumos = []
    for setor in setores:
        linhas = consultas.dados_do_setor(conn, setor["id"], ano_n)
        resumo = servico_ranking.resumir_setor(linhas, fator_ipca)
        resumo["setor_id"] = setor["id"]
        resumo["setor"] = setor["nome"]
        resumos.append(resumo)

    ordenados = servico_ranking.montar_ranking(resumos)
    itens = [
        SetorRanking(
            setor_id=item["setor_id"],
            setor=item["setor"],
            capex=_formatar_dinheiro(item["capex"]) or "0.00",
            intensidade=_como_float(item["intensidade"]),
            variacao=_como_float(item["variacao"]),
            tendencia=item["tendencia"],
            empresas=item["empresas"],
            empresas_fora=item["empresas_fora"],
        )
        for item in ordenados
    ]
    return RankingArea(area=area["nome"], setores=itens)


@router.get("/setores/{setor_id}/empresas", response_model=list[EmpresaSetor])
def empresas_setor(
    setor_id: int, conn: Connection = Depends(get_conn)
) -> list[EmpresaSetor]:
    ano_n = _ano_referencia(conn)
    linhas_ano_n = [
        linha
        for linha in consultas.dados_do_setor(conn, setor_id, ano_n)
        if int(linha["ano"]) == ano_n
    ]

    locais_por_cnpj: dict[str, list[dict]] = defaultdict(list)
    for local in consultas.locais(conn, ano_n):
        locais_por_cnpj[local["cnpj"]].append(local)

    resposta: list[EmpresaSetor] = []
    for linha in linhas_ano_n:
        capex = linha.get("capex")
        receita = linha.get("receita")
        if capex is not None and receita is not None and Decimal(str(receita)) > ZERO:
            intensidade = float(Decimal(str(capex)) / Decimal(str(receita)))
        else:
            intensidade = None

        uf_sede = linha.get("uf_sede")
        distribuicao = (
            servico_ranking.distribuir_uf(
                Decimal(str(capex)), uf_sede, locais_por_cnpj.get(linha["cnpj"], [])
            )
            if capex is not None
            else []
        )
        if distribuicao:
            principal = max(distribuicao, key=lambda item: item["valor"])
            uf = principal["uf"]
            origem_uf = principal["origem_uf"]
        else:
            uf = uf_sede
            origem_uf = "sede"

        resposta.append(
            EmpresaSetor(
                cnpj=linha["cnpj"],
                nome=linha["nome"],
                capex=_formatar_dinheiro(capex),
                intensidade=intensidade,
                uf=uf,
                origem_uf=origem_uf,
                situacao=linha["situacao"],
                fonte=linha["fonte"],
            )
        )
    return resposta
