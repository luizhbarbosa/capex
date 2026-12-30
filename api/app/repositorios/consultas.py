"""Consultas somente de leitura usadas pelas rotas da API."""

from sqlalchemy import text
from sqlalchemy.engine import Connection


def _consultar(conn: Connection, consulta, parametros: dict | None = None) -> list[dict]:
    return [dict(linha) for linha in conn.execute(consulta, parametros or {}).mappings()]


def listar_areas(conn: Connection) -> list[dict]:
    """Lista as áreas ativas em ordem de identificador."""
    consulta = text(
        """
        SELECT id, nome
        FROM area
        WHERE ativa = TRUE
        ORDER BY id
        """
    )
    return _consultar(conn, consulta)


def setores_da_area(conn: Connection, area_id: int) -> list[dict]:
    """Lista os setores associados a uma área ativa."""
    consulta = text(
        """
        SELECT setor.id, setor.nome
        FROM area
        JOIN area_setor ON area_setor.area_id = area.id
        JOIN setor ON setor.id = area_setor.setor_id
        WHERE area.id = :area_id AND area.ativa = TRUE
        ORDER BY setor.id
        """
    )
    return _consultar(conn, consulta, {"area_id": area_id})


def dados_do_setor(conn: Connection, setor_id: int, n: int) -> list[dict]:
    """Lista as empresas e dados anuais do setor para N e N-2."""
    ano_base = int(n) - 2
    consulta = text(
        """
        SELECT empresa.cnpj, empresa.nome, empresa.uf_sede,
               dado_anual.ano, dado_anual.capex, dado_anual.receita,
               dado_anual.demonstracao, dado_anual.versao,
               dado_anual.situacao, dado_anual.fonte, dado_anual.data_coleta
        FROM empresa
        JOIN dado_anual ON dado_anual.cnpj = empresa.cnpj
        WHERE empresa.setor_id = :setor_id
          AND dado_anual.ano IN (:ano_n, :ano_base)
        ORDER BY empresa.nome, dado_anual.ano
        """
    )
    return _consultar(
        conn,
        consulta,
        {"setor_id": setor_id, "ano_n": n, "ano_base": ano_base},
    )


def ipca(conn: Connection) -> list[dict]:
    """Lista os acumulados anuais de IPCA."""
    consulta = text(
        """
        SELECT ano, variacao_percentual
        FROM indice_ipca
        ORDER BY ano
        """
    )
    return _consultar(conn, consulta)


def locais(conn: Connection, ano: int) -> list[dict]:
    """Lista os locais de investimento informados para um ano."""
    consulta = text(
        """
        SELECT cnpj, ano, uf, valor, fonte, conferido_por
        FROM local_investimento
        WHERE ano = :ano
        ORDER BY cnpj, uf
        """
    )
    return _consultar(conn, consulta, {"ano": ano})


def ultima_execucao(conn: Connection) -> list[dict]:
    """Retorna a execução mais recente que terminou com sucesso, se houver."""
    consulta = text(
        """
        SELECT id, inicio, fim, status, ano_referencia,
               empresas_ok, empresas_com_falha, mensagem
        FROM execucao_coleta
        WHERE status = 'sucesso'
        ORDER BY id DESC
        LIMIT 1
        """
    )
    return _consultar(conn, consulta)
