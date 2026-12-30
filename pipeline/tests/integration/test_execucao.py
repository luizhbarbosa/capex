from decimal import Decimal

from sqlalchemy import text

from capex.carga.execucao import abrir_execucao, fechar_execucao, gravar_ipca


def test_ipca_atualiza(conn):
    gravar_ipca(conn, {2025: Decimal("3.1415")})
    gravar_ipca(conn, {2025: Decimal("4.2222")})

    linhas = conn.execute(
        text("SELECT variacao_percentual FROM indice_ipca WHERE ano = :ano"),
        {"ano": 2025},
    ).all()

    assert len(linhas) == 1
    assert linhas[0].variacao_percentual == Decimal("4.2222")


def test_falha_registrada(conn):
    id_execucao = abrir_execucao(conn)

    fechar_execucao(
        conn,
        id_execucao,
        "falha",
        ano=2025,
        ok=2,
        falhas=1,
        mensagem="falha simulada",
    )

    registro = conn.execute(
        text(
            """
            SELECT status, fim, ano_referencia, empresas_ok,
                   empresas_com_falha, mensagem
            FROM execucao_coleta
            WHERE id = :id
            """
        ),
        {"id": id_execucao},
    ).one()
    assert registro.status == "falha"
    assert registro.fim is not None
    assert registro.ano_referencia == 2025
    assert registro.empresas_ok == 2
    assert registro.empresas_com_falha == 1
    assert registro.mensagem == "falha simulada"

