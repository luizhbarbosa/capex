from typing import Any

import pandas as pd


COLUNAS_REGISTRO = [
    "cnpj",
    "ano",
    "nome",
    "uf_sede",
    "setor",
    "capex",
    "receita",
    "situacao",
    "fonte",
    "versao",
    "demonstracao",
]


def _sem_nan(valor: Any) -> Any:
    if valor is None:
        return None
    ausente = pd.isna(valor)
    return None if isinstance(ausente, bool) and ausente else valor


def _por_cnpj(dados: pd.DataFrame, coluna_valor: str) -> dict:
    if "cnpj" not in dados.columns:
        raise ValueError("DataFrame de entrada sem a coluna cnpj.")
    if coluna_valor not in dados.columns:
        raise ValueError(f"DataFrame de entrada sem a coluna {coluna_valor}.")

    resultado = {}
    for linha in dados.to_dict("records"):
        cnpj = _sem_nan(linha.get("cnpj"))
        if cnpj is not None:
            resultado.setdefault(cnpj, linha)
    return resultado


def montar(
    ano: int,
    classificadas: pd.DataFrame,
    capex: pd.DataFrame,
    receita: pd.DataFrame,
    fonte: str,
) -> tuple[list[dict], list[dict]]:
    """Junta as empresas classificadas aos dados anuais e separa as falhas."""
    colunas_classificadas = {"cnpj", "nome", "uf_sede", "setor"}
    ausentes = colunas_classificadas.difference(classificadas.columns)
    if ausentes:
        raise ValueError(
            "DataFrame de empresas sem colunas obrigatórias: "
            + ", ".join(sorted(ausentes))
        )

    capex_por_cnpj = _por_cnpj(capex, "capex")
    receita_por_cnpj = _por_cnpj(receita, "receita")
    registros = []
    falhas = []
    cnpjs_vistos = set()

    for empresa in classificadas.to_dict("records"):
        cnpj = _sem_nan(empresa.get("cnpj"))
        if cnpj is None:
            raise ValueError("Empresa classificada sem CNPJ.")
        if cnpj in cnpjs_vistos:
            raise ValueError(f"CNPJ repetido nas empresas classificadas: {cnpj}.")
        cnpjs_vistos.add(cnpj)

        dados_capex = capex_por_cnpj.get(cnpj, {})
        dados_receita = receita_por_cnpj.get(cnpj, {})
        valor_capex = _sem_nan(dados_capex.get("capex"))
        valor_receita = _sem_nan(dados_receita.get("receita"))
        versao = _sem_nan(dados_capex.get("versao"))
        demonstracao = _sem_nan(dados_capex.get("demonstracao"))
        if versao is None:
            versao = _sem_nan(dados_receita.get("versao"))
        if demonstracao is None:
            demonstracao = _sem_nan(dados_receita.get("demonstracao"))
        if versao is not None:
            versao = int(versao)

        situacao = "conferir" if valor_capex is None else "ok"
        registro = {
            "cnpj": cnpj,
            "ano": int(ano),
            "nome": _sem_nan(empresa.get("nome")),
            "uf_sede": _sem_nan(empresa.get("uf_sede")),
            "setor": _sem_nan(empresa.get("setor")),
            "capex": valor_capex,
            "receita": valor_receita,
            "situacao": situacao,
            "fonte": _sem_nan(fonte),
            "versao": versao,
            "demonstracao": demonstracao,
        }
        registros.append(registro)

        motivos = []
        if valor_capex is None:
            motivos.append("CAPEX não encontrado em conta elegível da DFC")
        if valor_receita is None:
            motivos.append("receita não encontrada na conta DRE 3.01")
        if versao is None or demonstracao is None:
            motivos.append("metadados de versão ou demonstração ausentes")
        if motivos:
            falhas.append({"cnpj": cnpj, "ano": int(ano), "motivo": "; ".join(motivos)})

    return registros, falhas
