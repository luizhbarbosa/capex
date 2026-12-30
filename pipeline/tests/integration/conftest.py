import pytest

from capex.carga.banco import criar_engine


@pytest.fixture(scope="session")
def engine():
    instancia = criar_engine()
    try:
        yield instancia
    finally:
        instancia.dispose()


@pytest.fixture
def conn(engine):
    conexao = engine.connect()
    transacao = conexao.begin()
    try:
        yield conexao
    finally:
        transacao.rollback()
        conexao.close()
