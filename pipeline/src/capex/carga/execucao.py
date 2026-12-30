from decimal import Decimal, InvalidOperation

from sqlalchemy import text
from sqlalchemy.engine import Connection


SQL_IPCA = text(
    """
    INSERT INTO indice_ipca (ano, variacao_percentual)
    VALUES (:ano, :variacao) AS novo
    ON DUPLICATE KEY UPDATE variacao_percentual = novo.variacao_percentual
    """
)
SQL_ABRIR_EXECUCAO = text(
    """
    INSERT INTO execucao_coleta (inicio, status)
    VALUES (CURRENT_TIMESTAMP, 'rodando')
    """
)
SQL_FECHAR_EXECUCAO = text(
    """
    UPDATE execucao_coleta
    SET fim = CURRENT_TIMESTAMP,
        status = :status,
        ano_referencia = :ano,
        empresas_ok = :ok,
        empresas_com_falha = :falhas,
        mensagem = :mensagem
    WHERE id = :id
    """
)


def gravar_ipca(conn: Connection, anual: dict[int, Decimal]) -> None:
    """Insere ou atualiza o acumulado percentual anual do IPCA."""
    for ano, variacao in anual.items():
        try:
            percentual = (
                variacao
                if isinstance(variacao, Decimal)
                else Decimal(str(variacao))
            )
        except (InvalidOperation, TypeError, ValueError) as erro:
            raise ValueError(f"Variação anual inválida para {ano}: {variacao!r}.") from erro
        if not percentual.is_finite():
            raise ValueError(f"Variação anual inválida para {ano}: {variacao!r}.")
        conn.execute(SQL_IPCA, {"ano": int(ano), "variacao": percentual})


def abrir_execucao(conn: Connection) -> int:
    """Abre uma execução de coleta e retorna seu identificador."""
    resultado = conn.execute(SQL_ABRIR_EXECUCAO)
    return int(resultado.lastrowid)


def fechar_execucao(
    conn: Connection,
    id: int,
    status: str,
    ano: int | None = None,
    ok: int = 0,
    falhas: int = 0,
    mensagem: str | None = None,
) -> None:
    """Fecha a execução e registra resultado e contagens."""
    if status not in {"sucesso", "falha"}:
        raise ValueError("status final deve ser 'sucesso' ou 'falha'.")
    resultado = conn.execute(
        SQL_FECHAR_EXECUCAO,
        {
            "id": id,
            "status": status,
            "ano": ano,
            "ok": ok,
            "falhas": falhas,
            "mensagem": mensagem,
        },
    )
    if resultado.rowcount == 0:
        raise ValueError(f"Execução não encontrada: {id}.")
