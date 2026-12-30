from decimal import Decimal

import pandas as pd

from capex.limpeza.leitura import ler_demonstracao
from capex.limpeza.receita import extrair_receita


def test_receita_normal(zip_dfp):
    dre = ler_demonstracao(zip_dfp(2025), 2025, "DRE")
    receitas = extrair_receita(dre)
    alfa = receitas[receitas["cnpj"] == "00.000.000/0001-01"].iloc[0]

    assert alfa["receita"] == Decimal("1000000")
    assert alfa["versao"] == 2
    assert alfa["demonstracao"] == "consolidada"


def test_receita_zero_nao_e_vazia(zip_dfp):
    dre = ler_demonstracao(zip_dfp(2025), 2025, "DRE")
    receitas = extrair_receita(dre)
    epsilon = receitas[receitas["cnpj"] == "00.000.000/0001-05"].iloc[0]

    assert epsilon["receita"] == Decimal("0")


def test_sem_conta_301_empresa_nao_aparece():
    dre = pd.DataFrame(
        [
            {
                "cnpj": "00.000.000/0001-99",
                "cd_conta": "3.01.01",
                "valor": Decimal("250"),
            }
        ]
    )

    receitas = extrair_receita(dre)

    assert receitas.empty
    assert list(receitas.columns) == ["cnpj", "receita", "versao", "demonstracao"]

