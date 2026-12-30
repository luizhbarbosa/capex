import re
import unicodedata

import pandas as pd


COLUNAS_SAIDA = ["cnpj", "nome", "uf_sede", "setor"]
COLUNAS_CADASTRO = {"CNPJ_CIA", "DENOM_SOCIAL", "UF", "SETOR_ATIV", "SIT"}
PREFIXO_HOLDING = re.compile(r"^emp\.\s*adm\.\s*part\.\s*-?\s*")


def normalizar_setor(texto: str) -> str:
    """Remove prefixo de holding, acentos e diferenças de caixa/espaços."""
    texto = "" if texto is None else str(texto)
    sem_marcas = "".join(
        caractere
        for caractere in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(caractere)
    )
    sem_prefixo = PREFIXO_HOLDING.sub("", sem_marcas.casefold())
    return " ".join(sem_prefixo.split())


def classificar(cadastro: pd.DataFrame, setores: list[str]) -> pd.DataFrame:
    """Classifica as companhias nos setores recebidos, priorizando cadastro ativo."""
    ausentes = COLUNAS_CADASTRO.difference(cadastro.columns)
    if ausentes:
        raise ValueError(
            "Cadastro sem colunas obrigatórias: " + ", ".join(sorted(ausentes))
        )

    setor_por_chave = {}
    for setor in setores:
        chave = normalizar_setor(setor)
        if chave:
            setor_por_chave.setdefault(chave, setor)
    if not setor_por_chave or cadastro.empty:
        return pd.DataFrame(columns=COLUNAS_SAIDA)

    dados = cadastro.copy()
    dados["_ordem"] = range(len(dados))
    dados["_ativo"] = (
        dados["SIT"].astype(str).str.strip().str.upper() == "ATIVO"
    )
    dados = dados.sort_values("_ativo", ascending=False, kind="stable")
    dados = dados.drop_duplicates(subset="CNPJ_CIA", keep="first")
    dados = dados.sort_values("_ordem", kind="stable")

    resultados = []
    for linha in dados.itertuples(index=False):
        chave_setor = normalizar_setor(linha.SETOR_ATIV)
        setor = setor_por_chave.get(chave_setor)
        if setor is None:
            continue
        resultados.append(
            {
                "cnpj": linha.CNPJ_CIA,
                "nome": linha.DENOM_SOCIAL,
                "uf_sede": linha.UF,
                "setor": setor,
            }
        )

    return pd.DataFrame(resultados, columns=COLUNAS_SAIDA)
