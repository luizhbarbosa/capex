import math
from decimal import Decimal

import pandas as pd

from capex.limpeza.capex import extrair_capex
from capex.limpeza.leitura import ler_demonstracao
from capex.limpeza.montagem import montar
from capex.limpeza.receita import extrair_receita
from capex.limpeza.setores import classificar


def _dados_2025(zip_dfp):
    cadastro = pd.DataFrame(
        [
            ["00.000.000/0001-01", "Alfa Energia", "BA", "Energia Elétrica", "ATIVO"],
            ["00.000.000/0001-02", "Beta Telecom", "SP", "Telecomunicações", "ATIVO"],
            [
                "00.000.000/0001-03",
                "Gama Transmissão",
                "MG",
                "Emp. Adm. Part. - Energia Elétrica",
                "ATIVO",
            ],
            [
                "00.000.000/0001-04",
                "Delta Sistemas",
                "SC",
                "Comunicação e Informática",
                "ATIVO",
            ],
            [
                "00.000.000/0001-05",
                "Épsilon Dados",
                "PR",
                "Comunicação e Informática",
                "ATIVO",
            ],
            ["00.000.000/0001-06", "Zeta Alimentos", "SP", "Alimentos", "ATIVO"],
        ],
        columns=["CNPJ_CIA", "DENOM_SOCIAL", "UF", "SETOR_ATIV", "SIT"],
    )
    setores = ["Energia Elétrica", "Telecomunicações", "Comunicação e Informática"]
    classificadas = classificar(cadastro, setores)
    zip_path = zip_dfp(2025)
    capex = extrair_capex(ler_demonstracao(zip_path, 2025, "DFC"))
    receita = extrair_receita(ler_demonstracao(zip_path, 2025, "DRE"))
    return classificadas, capex, receita


def _montagem(zip_dfp):
    classificadas, capex, receita = _dados_2025(zip_dfp)
    return montar(2025, classificadas, capex, receita, "fonte teste")


def test_cinco_registros_sem_zeta(zip_dfp):
    registros, _ = _montagem(zip_dfp)

    assert len(registros) == 5
    assert "00.000.000/0001-06" not in {registro["cnpj"] for registro in registros}


def test_delta_conferir_e_gera_falha(zip_dfp):
    registros, falhas = _montagem(zip_dfp)
    delta = next(r for r in registros if r["cnpj"] == "00.000.000/0001-04")

    assert delta["capex"] is None
    assert delta["situacao"] == "conferir"
    assert len(falhas) == 1
    assert falhas[0]["cnpj"] == delta["cnpj"]
    assert falhas[0]["ano"] == 2025
    assert falhas[0]["motivo"]


def test_sem_nan(zip_dfp):
    registros, falhas = _montagem(zip_dfp)

    assert all(
        not (isinstance(valor, float) and math.isnan(valor))
        for registro in registros
        for valor in registro.values()
    )
    assert all(
        not (isinstance(valor, float) and math.isnan(valor))
        for falha in falhas
        for valor in falha.values()
    )


def test_versao_e_demonstracao_preservadas(zip_dfp):
    registros, _ = _montagem(zip_dfp)
    alfa = next(r for r in registros if r["cnpj"] == "00.000.000/0001-01")
    beta = next(r for r in registros if r["cnpj"] == "00.000.000/0001-02")

    assert alfa["versao"] == 2
    assert alfa["demonstracao"] == "consolidada"
    assert beta["demonstracao"] == "individual"

