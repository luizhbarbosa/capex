from collections.abc import Callable
from numbers import Integral


def ano_referencia(contar: Callable[[int], int | None], ano_atual: int) -> int:
    """Retorna o ano mais recente com cobertura de ao menos 80% do anterior."""
    if not isinstance(ano_atual, Integral) or isinstance(ano_atual, bool) or ano_atual < 1:
        raise ValueError("ano_atual precisa ser um ano inteiro positivo.")

    cache: dict[int, int | None] = {}

    def contar_uma_vez(ano: int) -> int | None:
        if ano not in cache:
            quantidade = contar(ano)
            if quantidade is not None:
                if (
                    not isinstance(quantidade, Integral)
                    or isinstance(quantidade, bool)
                    or quantidade < 0
                ):
                    raise ValueError(f"Contagem inválida para {ano}: {quantidade!r}.")
                quantidade = int(quantidade)
            cache[ano] = quantidade
        return cache[ano]

    for ano in range(int(ano_atual), 0, -1):
        atual = contar_uma_vez(ano)
        if atual is None:
            continue
        anterior = contar_uma_vez(ano - 1)
        if anterior is not None and atual * 5 >= anterior * 4:
            return ano

    raise ValueError("Não foi encontrado ano com cobertura suficiente.")
