from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Connection


SQL_SETOR = text("SELECT id FROM setor WHERE nome = :nome")
SQL_EMPRESA = text(
    """
    INSERT INTO empresa (cnpj, nome, uf_sede, setor_id)
    VALUES (:cnpj, :nome, :uf_sede, :setor_id) AS nova
    ON DUPLICATE KEY UPDATE
        nome = nova.nome,
        uf_sede = nova.uf_sede,
        setor_id = nova.setor_id
    """
)
SQL_DADO_ANUAL = text(
    """
    INSERT INTO dado_anual (
        cnpj, ano, capex, receita, demonstracao, versao, situacao, fonte, data_coleta
    )
    VALUES (
        :cnpj, :ano, :capex, :receita, :demonstracao, :versao, :situacao,
        :fonte, CURRENT_TIMESTAMP
    ) AS nova
    ON DUPLICATE KEY UPDATE
        capex = IF(nova.versao >= dado_anual.versao, nova.capex, dado_anual.capex),
        receita = IF(nova.versao >= dado_anual.versao, nova.receita, dado_anual.receita),
        demonstracao = IF(
            nova.versao >= dado_anual.versao,
            nova.demonstracao,
            dado_anual.demonstracao
        ),
        situacao = IF(nova.versao >= dado_anual.versao, nova.situacao, dado_anual.situacao),
        fonte = IF(nova.versao >= dado_anual.versao, nova.fonte, dado_anual.fonte),
        data_coleta = IF(
            nova.versao >= dado_anual.versao,
            nova.data_coleta,
            dado_anual.data_coleta
        ),
        versao = IF(nova.versao >= dado_anual.versao, nova.versao, dado_anual.versao)
    """
)
CAMPOS_OBRIGATORIOS = {
    "cnpj",
    "ano",
    "nome",
    "capex",
    "receita",
    "demonstracao",
    "versao",
    "situacao",
    "fonte",
}


def _preparar_registro(conn: Connection, registro: Mapping[str, Any]) -> dict[str, Any]:
    ausentes = CAMPOS_OBRIGATORIOS.difference(registro)
    if ausentes:
        raise ValueError("Registro sem campos obrigatórios: " + ", ".join(sorted(ausentes)))

    setor_id = registro.get("setor_id")
    if setor_id is None:
        nome_setor = registro.get("setor")
        if not nome_setor:
            raise ValueError(f"Registro sem setor ou setor_id para CNPJ {registro['cnpj']}.")
        setor_id = conn.execute(SQL_SETOR, {"nome": nome_setor}).scalar_one_or_none()
        if setor_id is None:
            raise ValueError(f"Setor não encontrado no banco: {nome_setor!r}.")

    return {
        "cnpj": registro["cnpj"],
        "ano": int(registro["ano"]),
        "nome": registro["nome"],
        "uf_sede": registro.get("uf_sede"),
        "setor_id": int(setor_id),
        "capex": registro["capex"],
        "receita": registro["receita"],
        "demonstracao": registro["demonstracao"],
        "versao": int(registro["versao"]),
        "situacao": registro["situacao"],
        "fonte": registro["fonte"],
    }


def gravar(conn: Connection, registros: Sequence[Mapping[str, Any]]) -> int:
    """Grava empresas e dados anuais na transação aberta pelo chamador."""
    quantidade = 0
    for registro in registros:
        parametros = _preparar_registro(conn, registro)
        conn.execute(SQL_EMPRESA, parametros)
        conn.execute(SQL_DADO_ANUAL, parametros)
        quantidade += 1
    return quantidade
