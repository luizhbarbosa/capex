"""Comando para executar a coleta completa do pipeline CAPEX."""

import csv
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from capex.calculo.ano_referencia import ano_referencia
from capex.calculo.ipca import acumular
from capex.carga.banco import criar_engine, setores_ativos
from capex.carga.execucao import abrir_execucao, fechar_execucao, gravar_ipca
from capex.carga.gravar import gravar
from capex.coleta.cadastro import baixar_cadastro
from capex.coleta.dfp import ErroColeta, baixar_dfp
from capex.coleta.ipca import baixar_ipca
from capex.config import PASTA_DADOS
from capex.limpeza.capex import extrair_capex
from capex.limpeza.leitura import ler_demonstracao
from capex.limpeza.montagem import montar
from capex.limpeza.receita import extrair_receita
from capex.limpeza.setores import classificar


SQL_ULTIMA_COLETA = text(
    """
    SELECT empresas_ok, empresas_com_falha
    FROM execucao_coleta
    WHERE status = 'sucesso'
    ORDER BY id DESC
    LIMIT 1
    """
)


def _coletar(engine: Engine) -> dict[str, Any]:
    """Baixa as fontes e monta os registros de N e N-2."""
    PASTA_DADOS.mkdir(parents=True, exist_ok=True)
    caminhos: dict[int, Path] = {}

    def contar(ano: int) -> int | None:
        try:
            caminho = caminhos.get(ano)
            if caminho is None:
                caminho = baixar_dfp(ano, PASTA_DADOS)
                caminhos[ano] = caminho
        except ErroColeta:
            return None
        demonstracao = ler_demonstracao(caminho, ano, "DFC")
        return int(demonstracao["cnpj"].nunique())

    ano = ano_referencia(contar, date.today().year)
    caminho_cadastro = baixar_cadastro(PASTA_DADOS)
    cadastro = pd.read_csv(caminho_cadastro, sep=";", encoding="latin-1", dtype=str)
    with engine.connect() as conn:
        setores = [nome for _, nome in setores_ativos(conn)]
    classificadas = classificar(cadastro, setores)

    registros: list[dict[str, Any]] = []
    falhas: list[dict[str, Any]] = []
    for ano_coleta in (ano, ano - 2):
        caminho = caminhos.get(ano_coleta)
        if caminho is None:
            caminho = baixar_dfp(ano_coleta, PASTA_DADOS)
            caminhos[ano_coleta] = caminho
        dfc = ler_demonstracao(caminho, ano_coleta, "DFC")
        dre = ler_demonstracao(caminho, ano_coleta, "DRE")
        cnpjs_dfp = set(dfc["cnpj"]) | set(dre["cnpj"])
        empresas_ano = classificadas[classificadas["cnpj"].isin(cnpjs_dfp)]
        capex = extrair_capex(dfc)
        receita = extrair_receita(dre)
        anuais, falhas_ano = montar(
            ano_coleta,
            empresas_ano,
            capex,
            receita,
            f"DFP da CVM {ano_coleta}",
        )
        registros.extend(anuais)
        falhas.extend(falhas_ano)

    ipca_mensal = baixar_ipca(ano - 1, ano)
    return {
        "ano": ano,
        "registros": registros,
        "ipca": acumular(ipca_mensal),
        "falhas": falhas,
    }


def _salvar_falhas(falhas: list[dict[str, Any]]) -> None:
    caminho = PASTA_DADOS / "falhas.csv"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        campos = ["cnpj", "ano", "motivo"]
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(
            {campo: falha.get(campo, "") for campo in campos} for falha in falhas
        )


def main(engine: Engine | None = None, coleta=None) -> int:
    """Executa uma coleta; retorna zero em sucesso e um quando há falha."""
    engine = engine or criar_engine()
    id_execucao = None
    falhas: list[dict[str, Any]] = []
    try:
        with engine.begin() as conn:
            id_execucao = abrir_execucao(conn)

        coletor = coleta if coleta is not None else lambda: _coletar(engine)
        resultado = coletor()
        ano = int(resultado["ano"])
        registros = list(resultado["registros"])
        falhas = list(resultado.get("falhas", []))
        ipca = resultado.get("ipca", {})

        with engine.connect() as conn:
            ultima = conn.execute(SQL_ULTIMA_COLETA).one_or_none()
        if ultima is not None:
            quantidade_anterior = int(ultima.empresas_ok or 0) + int(
                ultima.empresas_com_falha or 0
            )
            if len(registros) * 2 < quantidade_anterior:
                raise ErroColeta(
                    "Coleta abortada: chegaram menos da metade das empresas da "
                    "última coleta concluída com sucesso."
                )

        quantidade_falha = min(len(falhas), len(registros))
        quantidade_ok = len(registros) - quantidade_falha
        with engine.begin() as conn:
            gravar(conn, registros)
            gravar_ipca(conn, ipca)
            fechar_execucao(
                conn,
                id_execucao,
                "sucesso",
                ano=ano,
                ok=quantidade_ok,
                falhas=quantidade_falha,
            )

        try:
            _salvar_falhas(falhas)
        except OSError as erro_arquivo:
            print(f"Não foi possível gravar pipeline/dados/falhas.csv: {erro_arquivo}")
        print(
            f"Coleta concluída: ano de referência {ano}; "
            f"{quantidade_ok} empresas sem falha; "
            f"{quantidade_falha} empresas com falha; "
            f"{len(registros)} registros gravados."
        )
        return 0
    except Exception as erro:
        falhas.append({"cnpj": "", "ano": locals().get("ano", ""), "motivo": str(erro)})
        if id_execucao is not None:
            try:
                with engine.begin() as conn:
                    fechar_execucao(
                        conn,
                        id_execucao,
                        "falha",
                        ano=locals().get("ano"),
                        ok=0,
                        falhas=len(falhas),
                        mensagem=str(erro)[:1000],
                    )
            except Exception as erro_registro:
                print(f"Não foi possível registrar a falha da execução: {erro_registro}")
        try:
            _salvar_falhas(falhas)
        except OSError as erro_arquivo:
            print(f"Não foi possível gravar pipeline/dados/falhas.csv: {erro_arquivo}")
        print(f"Coleta falhou: {erro}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
