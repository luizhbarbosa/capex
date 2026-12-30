from decimal import Decimal, InvalidOperation

import pandas as pd


COLUNAS_SAIDA = ["cnpj", "receita", "versao", "demonstracao"]


def extrair_receita(dre: pd.DataFrame) -> pd.DataFrame:
    """Extrai a receita da conta DRE 3.01, mantendo valores como Decimal."""
    colunas_necessarias = {"cnpj", "cd_conta", "valor"}
    ausentes = colunas_necessarias.difference(dre.columns)
    if ausentes:
        raise ValueError(
            "DataFrame DRE sem colunas obrigatórias: " + ", ".join(sorted(ausentes))
        )

    selecionadas = dre[dre["cd_conta"].astype(str) == "3.01"]
    resultados = []
    for linha in selecionadas.itertuples(index=False):
        try:
            receita = (
                linha.valor
                if isinstance(linha.valor, Decimal)
                else Decimal(str(linha.valor))
            )
        except (InvalidOperation, TypeError, ValueError) as erro:
            raise ValueError(
                f"Valor de receita inválido para CNPJ {linha.cnpj}: {linha.valor!r}."
            ) from erro
        versao = getattr(linha, "versao", None)
        demonstracao = getattr(linha, "demonstracao", None)
        if pd.isna(versao):
            versao = None
        if pd.isna(demonstracao):
            demonstracao = None
        resultados.append(
            {
                "cnpj": linha.cnpj,
                "receita": receita,
                "versao": int(versao) if versao is not None else None,
                "demonstracao": demonstracao,
            }
        )

    return pd.DataFrame(resultados, columns=COLUNAS_SAIDA)
