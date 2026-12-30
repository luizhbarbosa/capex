from decimal import Decimal, InvalidOperation
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pandas as pd


COLUNAS_SAIDA = [
    "cnpj",
    "nome",
    "versao",
    "cd_conta",
    "ds_conta",
    "valor",
    "demonstracao",
]
COLUNAS_ORIGEM = {
    "CNPJ_CIA",
    "DENOM_CIA",
    "VERSAO",
    "ORDEM_EXERC",
    "ESCALA_MOEDA",
    "CD_CONTA",
    "DS_CONTA",
    "VL_CONTA",
}
FATOR_ESCALA = {"UNIDADE": Decimal("1"), "MIL": Decimal("1000")}


def ler_demonstracao(zip_path: Path, ano: int, tipo: str) -> pd.DataFrame:
    """Lê e padroniza as linhas DFC ou DRE de um ZIP DFP anual."""
    tipo = tipo.upper()
    if tipo == "DFC":
        nomes_arquivos = [
            f"dfp_cia_aberta_DFC_{metodo}_{consolidacao}_{ano}.csv"
            for metodo in ("MI", "MD")
            for consolidacao in ("con", "ind")
        ]
    elif tipo == "DRE":
        nomes_arquivos = [
            f"dfp_cia_aberta_DRE_{consolidacao}_{ano}.csv"
            for consolidacao in ("con", "ind")
        ]
    else:
        raise ValueError("tipo deve ser 'DFC' ou 'DRE'.")

    quadros = []
    with ZipFile(zip_path) as arquivo_zip:
        nomes_disponiveis = set(arquivo_zip.namelist())
        for nome_arquivo in nomes_arquivos:
            if nome_arquivo not in nomes_disponiveis:
                continue
            conteudo = arquivo_zip.read(nome_arquivo)
            quadro = pd.read_csv(
                BytesIO(conteudo),
                sep=";",
                encoding="latin-1",
                dtype=str,
                keep_default_na=False,
            )
            ausentes = COLUNAS_ORIGEM.difference(quadro.columns)
            if ausentes:
                raise ValueError(
                    f"Arquivo {nome_arquivo} sem colunas obrigatórias: "
                    f"{', '.join(sorted(ausentes))}."
                )
            quadro["origem"] = "consolidada" if "_con_" in nome_arquivo else "individual"
            quadros.append(quadro)

    if not quadros:
        raise FileNotFoundError(f"O ZIP não contém arquivos {tipo} para {ano}.")

    dados = pd.concat(quadros, ignore_index=True)
    dados = dados[dados["ORDEM_EXERC"] == "ÚLTIMO"].copy()
    if dados.empty:
        return pd.DataFrame(columns=COLUNAS_SAIDA)

    cnpjs_consolidados = set(
        dados.loc[dados["origem"] == "consolidada", "CNPJ_CIA"]
    )
    dados = dados[
        (dados["origem"] == "consolidada")
        | ~dados["CNPJ_CIA"].isin(cnpjs_consolidados)
    ].copy()
    dados["VERSAO"] = pd.to_numeric(dados["VERSAO"], errors="raise")
    maiores_versoes = dados.groupby("CNPJ_CIA")["VERSAO"].transform("max")
    dados = dados[dados["VERSAO"] == maiores_versoes].copy()

    escalas_desconhecidas = sorted(set(dados["ESCALA_MOEDA"]) - set(FATOR_ESCALA))
    if escalas_desconhecidas:
        raise ValueError(
            "ESCALA_MOEDA desconhecida: " + ", ".join(escalas_desconhecidas)
        )

    linhas = []
    for linha in dados.itertuples(index=False):
        fator = FATOR_ESCALA[linha.ESCALA_MOEDA]
        try:
            valor = Decimal(linha.VL_CONTA) * fator
        except (InvalidOperation, TypeError, ValueError) as erro:
            raise ValueError(
                f"VL_CONTA inválido para CNPJ {linha.CNPJ_CIA}: {linha.VL_CONTA!r}."
            ) from erro
        linhas.append(
            {
                "cnpj": linha.CNPJ_CIA,
                "nome": linha.DENOM_CIA,
                "versao": int(linha.VERSAO),
                "cd_conta": linha.CD_CONTA,
                "ds_conta": linha.DS_CONTA,
                "valor": valor,
                "demonstracao": linha.origem,
            }
        )

    return pd.DataFrame(linhas, columns=COLUNAS_SAIDA)
