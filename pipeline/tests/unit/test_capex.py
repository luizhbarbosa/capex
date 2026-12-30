from decimal import Decimal

from capex.limpeza.capex import extrair_capex
from capex.limpeza.leitura import ler_demonstracao


def _resultado_capex(zip_dfp, ano=2025):
    dfc = ler_demonstracao(zip_dfp(ano), ano, "DFC")
    return extrair_capex(dfc)


def test_alfa_ignora_subconta_venda_e_conta_601(zip_dfp):
    resultado = _resultado_capex(zip_dfp)
    alfa = resultado[resultado["cnpj"] == "00.000.000/0001-01"].iloc[0]

    assert alfa["capex"] == Decimal("150000")
    assert alfa["contas_usadas"] == ["6.02.01", "6.02.03"]
    assert alfa["versao"] == 2
    assert alfa["demonstracao"] == "consolidada"


def test_ativo_de_contrato(zip_dfp):
    resultado = _resultado_capex(zip_dfp)
    gama = resultado[resultado["cnpj"] == "00.000.000/0001-03"].iloc[0]

    assert gama["capex"] == Decimal("80000")


def test_sem_conta_retorna_none(zip_dfp):
    resultado = _resultado_capex(zip_dfp)
    delta = resultado[resultado["cnpj"] == "00.000.000/0001-04"].iloc[0]

    assert delta["capex"] is None
    assert delta["capex"] != Decimal("0")


def test_acento_em_intangivel_e_reconhecido(zip_dfp):
    resultado = _resultado_capex(zip_dfp)
    alfa = resultado[resultado["cnpj"] == "00.000.000/0001-01"].iloc[0]

    assert "6.02.03" in alfa["contas_usadas"]

