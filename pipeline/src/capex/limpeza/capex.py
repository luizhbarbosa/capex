import unicodedata
from decimal import Decimal, InvalidOperation

import pandas as pd


PALAVRAS_CHAVE = (
    "imobilizad",
    "intangiv",
    "ativo de contrato",
    "ativo contratual",
)
COLUNAS_SAIDA = ["cnpj", "capex", "contas_usadas", "versao", "demonstracao"]


def sem_acento(texto: str) -> str:
    """Retorna texto em minúsculas e sem marcas de acentuação."""
    texto = "" if texto is None else str(texto)
    normalizado = unicodedata.normalize("NFKD", texto)
    return "".join(
        caractere for caractere in normalizado if not unicodedata.combining(caractere)
    ).lower()


def _tem_ancestral_selecionado(codigo: str, codigos_selecionados: set[str]) -> bool:
    partes = codigo.split(".")
    return any(
        ".".join(partes[:indice]) in codigos_selecionados
        for indice in range(1, len(partes))
    )


def extrair_capex(dfc: pd.DataFrame) -> pd.DataFrame:
    """Extrai CAPEX em reais e registra as contas selecionadas por empresa."""
    colunas_necessarias = {"cnpj", "cd_conta", "ds_conta", "valor"}
    ausentes = colunas_necessarias.difference(dfc.columns)
    if ausentes:
        raise ValueError(
            "DataFrame DFC sem colunas obrigatórias: " + ", ".join(sorted(ausentes))
        )

    resultados = []
    for cnpj, empresa in dfc.groupby("cnpj", sort=False, dropna=False):
        versao = empresa.iloc[0].get("versao")
        demonstracao = empresa.iloc[0].get("demonstracao")
        if pd.isna(versao):
            versao = None
        else:
            versao = int(versao)
        if pd.isna(demonstracao):
            demonstracao = None

        linhas_candidatas = []
        for linha in empresa.itertuples(index=False):
            codigo = str(linha.cd_conta).strip()
            if not codigo.startswith("6.02."):
                continue

            descricao = sem_acento(linha.ds_conta)
            if not any(palavra in descricao for palavra in PALAVRAS_CHAVE):
                continue

            try:
                valor = (
                    linha.valor
                    if isinstance(linha.valor, Decimal)
                    else Decimal(str(linha.valor))
                )
            except (InvalidOperation, TypeError, ValueError) as erro:
                raise ValueError(
                    f"Valor de CAPEX inválido para CNPJ {cnpj}: {linha.valor!r}."
                ) from erro
            if valor < 0:
                linhas_candidatas.append((codigo, valor))

        codigos_selecionados = {codigo for codigo, _ in linhas_candidatas}
        linhas_contadas = [
            (codigo, valor)
            for codigo, valor in linhas_candidatas
            if not _tem_ancestral_selecionado(codigo, codigos_selecionados)
        ]

        if linhas_contadas:
            contas_usadas = list(dict.fromkeys(codigo for codigo, _ in linhas_contadas))
            capex = sum((-valor for _, valor in linhas_contadas), start=Decimal("0"))
        else:
            contas_usadas = []
            capex = None

        resultados.append(
            {
                "cnpj": cnpj,
                "capex": capex,
                "contas_usadas": contas_usadas,
                "versao": versao,
                "demonstracao": demonstracao,
            }
        )

    return pd.DataFrame(resultados, columns=COLUNAS_SAIDA)
