import pytest
from sqlalchemy import create_engine, text

from app.banco import engine as engine_configurado


@pytest.fixture(scope="module")
def engine_teste():
    engine = create_engine(
        engine_configurado.url.set(database="capex_teste"),
        pool_pre_ping=True,
    )
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def conn(engine_teste):
    conexao = engine_teste.connect()
    transacao = conexao.begin()
    try:
        yield conexao
    finally:
        transacao.rollback()
        conexao.close()


def test_areas(conn):
    from app.repositorios.consultas import listar_areas

    areas = listar_areas(conn)

    assert len(areas) == 2
    assert {area["nome"] for area in areas} == {"Computação", "Elétrica"}


def test_area_inexistente(conn):
    from app.repositorios.consultas import setores_da_area

    assert setores_da_area(conn, 999) == []


def test_ultima_com_sucesso(conn):
    from app.repositorios.consultas import ultima_execucao

    for status in ("sucesso", "falha"):
        conn.execute(
            text(
                "INSERT INTO execucao_coleta "
                "(inicio, fim, status, ano_referencia, empresas_ok, empresas_com_falha) "
                "VALUES (CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, :status, 2025, 7, 0)"
            ),
            {"status": status},
        )

    execucoes = ultima_execucao(conn)

    assert len(execucoes) == 1
    assert execucoes[0]["status"] == "sucesso"
    assert execucoes[0]["ano_referencia"] == 2025
