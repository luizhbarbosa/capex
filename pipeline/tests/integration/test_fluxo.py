from decimal import Decimal
from urllib.parse import urlsplit, urlunsplit

import pandas as pd
import pytest
from sqlalchemy import create_engine, text

from capex.calculo.ipca import acumular
from capex.coleta.dfp import ErroColeta
from capex.config import url_banco
from capex.limpeza.capex import extrair_capex
from capex.limpeza.leitura import ler_demonstracao
from capex.limpeza.montagem import montar
from capex.limpeza.receita import extrair_receita
from capex.limpeza.setores import classificar


@pytest.fixture
def engine_teste():
    partes = urlsplit(url_banco())
    caminho = "/capex_teste"
    url = urlunsplit((partes.scheme, partes.netloc, caminho, partes.query, partes.fragment))
    engine = create_engine(url, pool_pre_ping=True)
    try:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM local_investimento"))
            conn.execute(text("DELETE FROM dado_anual"))
            conn.execute(text("DELETE FROM empresa"))
            conn.execute(text("DELETE FROM indice_ipca"))
            conn.execute(text("DELETE FROM execucao_coleta"))
        yield engine
    finally:
        engine.dispose()


@pytest.fixture(autouse=True)
def pasta_dados_temporaria(tmp_path, monkeypatch):
    from capex import __main__ as programa

    monkeypatch.setattr(programa, "PASTA_DADOS", tmp_path / "dados")


def _coleta_fixture(zip_dfp):
    cadastro = pd.DataFrame(
        [
            ("00.000.000/0001-01", "Alfa Energia", "BA", "Energia Elétrica", "ATIVO"),
            ("00.000.000/0001-02", "Beta Telecom", "SP", "Telecomunicações", "ATIVO"),
            ("00.000.000/0001-03", "Gama Transmissão", "MG", "Emp. Adm. Part. - Energia Elétrica", "ATIVO"),
            ("00.000.000/0001-04", "Delta Sistemas", "SC", "Comunicação e Informática", "ATIVO"),
            ("00.000.000/0001-05", "Épsilon Dados", "PR", "Comunicação e Informática", "ATIVO"),
        ],
        columns=["CNPJ_CIA", "DENOM_SOCIAL", "UF", "SETOR_ATIV", "SIT"],
    )
    classificadas = classificar(
        cadastro,
        ["Energia Elétrica", "Telecomunicações", "Comunicação e Informática"],
    )
    registros = []
    falhas = []
    for ano in (2025, 2023):
        caminho = zip_dfp(ano)
        dfc = ler_demonstracao(caminho, ano, "DFC")
        dre = ler_demonstracao(caminho, ano, "DRE")
        cnpjs = set(dfc["cnpj"]) | set(dre["cnpj"])
        registros_ano, falhas_ano = montar(
            ano,
            classificadas[classificadas["cnpj"].isin(cnpjs)],
            extrair_capex(dfc),
            extrair_receita(dre),
            f"DFP da CVM {ano}",
        )
        registros.extend(registros_ano)
        falhas.extend(falhas_ano)
    return {
        "ano": 2025,
        "registros": registros,
        "ipca": {2024: Decimal("4.5000"), 2025: Decimal("4.0000")},
        "falhas": falhas,
    }


def test_fluxo_completo(engine_teste, zip_dfp):
    from capex.__main__ import main

    assert main(engine=engine_teste, coleta=lambda: _coleta_fixture(zip_dfp)) == 0
    with engine_teste.connect() as conn:
        quantidade = conn.execute(
            text("SELECT COUNT(*) FROM dado_anual WHERE ano IN (2023, 2025)")
        ).scalar_one()
    assert quantidade == 7


def test_repetir(engine_teste, zip_dfp):
    from capex.__main__ import main

    coleta = lambda: _coleta_fixture(zip_dfp)
    assert main(engine=engine_teste, coleta=coleta) == 0
    assert main(engine=engine_teste, coleta=coleta) == 0
    with engine_teste.connect() as conn:
        quantidade = conn.execute(
            text("SELECT COUNT(*) FROM dado_anual WHERE ano IN (2023, 2025)")
        ).scalar_one()
    assert quantidade == 7


def test_poucas_empresas(engine_teste):
    from capex.__main__ import main

    with engine_teste.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO execucao_coleta "
                "(inicio, fim, status, ano_referencia, empresas_ok, empresas_com_falha) "
                "VALUES (CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, 'sucesso', 2025, 100, 0)"
            )
        )
    with engine_teste.connect() as conn:
        antes = conn.execute(text("SELECT COUNT(*) FROM dado_anual")).scalar_one()
    uma_empresa = {
        "ano": 2025,
        "registros": [{"situacao": "ok"}],
        "ipca": {},
        "falhas": [],
    }

    assert main(engine=engine_teste, coleta=lambda: uma_empresa) == 1
    with engine_teste.connect() as conn:
        depois = conn.execute(text("SELECT COUNT(*) FROM dado_anual")).scalar_one()
    assert depois == antes


def test_download_falha(engine_teste):
    from capex.__main__ import main

    def falhar():
        raise ErroColeta("falha simulada no download")

    assert main(engine=engine_teste, coleta=falhar) == 1
    with engine_teste.connect() as conn:
        status = conn.execute(
            text("SELECT status FROM execucao_coleta ORDER BY id DESC LIMIT 1")
        ).scalar_one()
    assert status == "falha"
