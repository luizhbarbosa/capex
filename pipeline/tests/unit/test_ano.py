import pytest

from capex.calculo.ano_referencia import ano_referencia


def _contagem_por_ano(valores):
    return lambda ano: valores.get(ano)


def test_completo():
    contar = _contagem_por_ano({2026: None, 2025: 95, 2024: 100})

    assert ano_referencia(contar, 2026) == 2025


def test_incompleto():
    contar = _contagem_por_ano({2026: 10, 2025: 95, 2024: 100})

    assert ano_referencia(contar, 2026) == 2025


def test_limite_de_oitenta_por_cento():
    contar = _contagem_por_ano({2026: 80, 2025: 100})

    assert ano_referencia(contar, 2026) == 2026


def test_nenhum_ano_valido():
    contar = _contagem_por_ano({})

    with pytest.raises(ValueError):
        ano_referencia(contar, 2026)

