from decimal import Decimal

from capex.calculo.ipca import acumular


def _meses(valor, quantidade=12, ano=2025):
    return [(ano, mes, Decimal(str(valor))) for mes in range(1, quantidade + 1)]


def test_um_por_cento():
    resultado = acumular(_meses("1"))

    assert resultado[2025] == Decimal("12.6825")


def test_zero():
    resultado = acumular(_meses("0"))

    assert resultado[2025] == Decimal("0")


def test_ano_incompleto_nao_entra():
    resultado = acumular(_meses("1", quantidade=11))

    assert 2025 not in resultado
    assert resultado == {}

