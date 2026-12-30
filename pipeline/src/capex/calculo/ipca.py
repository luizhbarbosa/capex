from decimal import Decimal, InvalidOperation


MESES_DO_ANO = set(range(1, 13))
QUATRO_CASAS = Decimal("0.0001")


def acumular(mensal: list[tuple[int, int, Decimal]]) -> dict[int, Decimal]:
    """Compõe a variação mensal e retorna percentuais anuais com quatro casas."""
    por_ano: dict[int, dict[int, Decimal]] = {}
    for registro in mensal:
        try:
            ano, mes, valor = registro
            ano = int(ano)
            mes = int(mes)
            variacao = valor if isinstance(valor, Decimal) else Decimal(str(valor))
        except (TypeError, ValueError, InvalidOperation) as erro:
            raise ValueError(f"Registro mensal de IPCA inválido: {registro!r}.") from erro

        if mes not in MESES_DO_ANO:
            raise ValueError(f"Mês inválido no IPCA: {mes}.")
        if not variacao.is_finite():
            raise ValueError(f"Variação mensal inválida para {ano}-{mes:02d}.")

        meses = por_ano.setdefault(ano, {})
        if mes in meses:
            raise ValueError(f"Mês de IPCA repetido: {ano}-{mes:02d}.")
        meses[mes] = variacao

    acumulados = {}
    for ano, meses in sorted(por_ano.items()):
        if set(meses) != MESES_DO_ANO:
            continue

        fator = Decimal("1")
        for mes in range(1, 13):
            fator *= Decimal("1") + meses[mes] / Decimal("100")
        acumulados[ano] = ((fator - Decimal("1")) * Decimal("100")).quantize(
            QUATRO_CASAS
        )

    return acumulados
