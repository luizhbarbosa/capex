"""Cálculos de agregação do ranking, mantidos puros e com Decimal."""

from collections.abc import Mapping, Sequence
from decimal import Decimal, InvalidOperation
from typing import Any


UM = Decimal("1")
CEM = Decimal("100")
LIMITE_TENDENCIA = Decimal("0.10")
ZERO = Decimal("0")


def _decimal(valor: Any, nome: str) -> Decimal:
    try:
        numero = valor if isinstance(valor, Decimal) else Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError) as erro:
        raise ValueError(f"{nome} precisa ser um número decimal válido.") from erro
    if not numero.is_finite():
        raise ValueError(f"{nome} precisa ser finito.")
    return numero


def _ipca_por_ano(ipca: Mapping | Sequence[Mapping]) -> dict[int, Decimal]:
    if isinstance(ipca, Mapping):
        return {int(ano): _decimal(valor, f"IPCA {ano}") for ano, valor in ipca.items()}
    return {
        int(linha["ano"]): _decimal(
            linha["variacao_percentual"], f"IPCA {linha['ano']}"
        )
        for linha in ipca
    }


def fator(ipca: Mapping | Sequence[Mapping], n: int) -> Decimal:
    """Compõe o fator de correção de N-2 a preços de N."""
    por_ano = _ipca_por_ano(ipca)
    anos_necessarios = (int(n) - 1, int(n))
    ausentes = [ano for ano in anos_necessarios if ano not in por_ano]
    if ausentes:
        raise ValueError("IPCA anual ausente para: " + ", ".join(map(str, ausentes)))

    return (UM + por_ano[anos_necessarios[0]] / CEM) * (
        UM + por_ano[anos_necessarios[1]] / CEM
    )


def tendencia(
    atual: Decimal | None, base: Decimal | None
) -> tuple[Decimal | None, str]:
    """Calcula a variação relativa e aplica os limites inclusivos de 10%."""
    if atual is None or base is None:
        return None, "sem_base"
    atual_decimal = _decimal(atual, "CAPEX atual")
    base_decimal = _decimal(base, "CAPEX base")
    if base_decimal <= ZERO:
        return None, "sem_base"

    variacao = atual_decimal / base_decimal - UM
    if variacao >= LIMITE_TENDENCIA:
        rotulo = "crescendo"
    elif variacao <= -LIMITE_TENDENCIA:
        rotulo = "caindo"
    else:
        rotulo = "estavel"
    return variacao, rotulo


def resumir_setor(linhas: Sequence[Mapping[str, Any]], fator: Decimal) -> dict:
    """Agrega os valores atuais e compara CAPEX corrigido de N-2."""
    if not linhas:
        return {
            "setor_id": None,
            "setor": None,
            "capex": ZERO,
            "intensidade": None,
            "variacao": None,
            "tendencia": "sem_base",
            "empresas": 0,
            "empresas_fora": 0,
        }

    fator_decimal = _decimal(fator, "Fator IPCA")
    if fator_decimal < ZERO:
        raise ValueError("Fator IPCA não pode ser negativo.")
    ano_n = max(int(linha["ano"]) for linha in linhas)
    ano_base = ano_n - 2
    atuais: dict[Any, Mapping[str, Any]] = {}
    bases: dict[Any, Mapping[str, Any]] = {}
    for linha in linhas:
        ano = int(linha["ano"])
        cnpj = linha["cnpj"]
        if ano == ano_n:
            atuais[cnpj] = linha
        elif ano == ano_base:
            bases[cnpj] = linha

    elegiveis = {
        cnpj: linha
        for cnpj, linha in atuais.items()
        if linha.get("situacao") == "ok" and linha.get("capex") is not None
    }
    capex_atual = sum(
        (_decimal(linha["capex"], "CAPEX atual") for linha in elegiveis.values()),
        start=ZERO,
    )

    receitas_validas = [
        linha
        for linha in elegiveis.values()
        if linha.get("receita") is not None
        and _decimal(linha["receita"], "Receita") > ZERO
    ]
    receita_total = sum(
        (_decimal(linha["receita"], "Receita") for linha in receitas_validas),
        start=ZERO,
    )
    capex_para_intensidade = sum(
        (_decimal(linha["capex"], "CAPEX atual") for linha in receitas_validas),
        start=ZERO,
    )
    intensidade = (
        capex_para_intensidade / receita_total if receita_total > ZERO else None
    )

    cnpjs_com_base = [
        cnpj
        for cnpj, linha_atual in elegiveis.items()
        if cnpj in bases
        and bases[cnpj].get("situacao") == "ok"
        and bases[cnpj].get("capex") is not None
    ]
    if cnpjs_com_base:
        total_atual_com_base = sum(
            (_decimal(elegiveis[cnpj]["capex"], "CAPEX atual") for cnpj in cnpjs_com_base),
            start=ZERO,
        )
        total_base_corrigido = sum(
            (_decimal(bases[cnpj]["capex"], "CAPEX base") * fator_decimal
             for cnpj in cnpjs_com_base),
            start=ZERO,
        )
    else:
        total_atual_com_base = None
        total_base_corrigido = None
    variacao, rotulo = tendencia(total_atual_com_base, total_base_corrigido)

    linha_setor = next(iter(atuais.values()), next(iter(linhas)))
    empresas_fora = {
        cnpj for cnpj, linha in atuais.items() if linha.get("situacao") == "conferir"
    }
    return {
        "setor_id": linha_setor.get("setor_id"),
        "setor": linha_setor.get("setor"),
        "capex": capex_atual,
        "intensidade": intensidade,
        "variacao": variacao,
        "tendencia": rotulo,
        "empresas": len(elegiveis),
        "empresas_fora": len(empresas_fora),
    }


def montar_ranking(setores: Sequence[Mapping[str, Any]]) -> list[dict]:
    """Ordena setores por CAPEX decrescente, deixando valores ausentes no fim."""
    return sorted(
        (dict(setor) for setor in setores),
        key=lambda setor: (
            setor.get("capex") is None,
            -_decimal(setor["capex"], "CAPEX do setor")
            if setor.get("capex") is not None
            else ZERO,
            str(setor.get("setor", "")),
        ),
    )


def distribuir_uf(
    total: Decimal,
    uf_sede: str | None,
    locais: Sequence[Mapping[str, Any]],
) -> list[dict]:
    """Distribui CAPEX por UFs informadas e atribui o saldo à sede."""
    total_decimal = _decimal(total, "CAPEX total")
    if total_decimal < ZERO:
        raise ValueError("CAPEX total não pode ser negativo.")

    validos = [
        local
        for local in locais
        if local.get("uf")
        and local.get("valor") is not None
        and str(local.get("fonte", "")).strip()
    ]
    if validos:
        valores: dict[str, Decimal] = {}
        for local in validos:
            valor = _decimal(local["valor"], "Valor local")
            if valor < ZERO:
                raise ValueError("Valor local não pode ser negativo.")
            uf = str(local["uf"])
            valores[uf] = valores.get(uf, ZERO) + valor
        soma_locais = sum(valores.values(), start=ZERO)
        if soma_locais > total_decimal:
            raise ValueError("Valores locais excedem o CAPEX total.")
        distribuicao = [
            {"uf": uf, "valor": valor, "origem_uf": "informado"}
            for uf, valor in valores.items()
        ]
        restante = total_decimal - soma_locais
        if restante > ZERO and uf_sede:
            existente = next(
                (linha for linha in distribuicao if linha["uf"] == uf_sede), None
            )
            if existente is None:
                distribuicao.append(
                    {"uf": uf_sede, "valor": restante, "origem_uf": "sede"}
                )
            else:
                existente["valor"] += restante
        return distribuicao

    locais_com_uf = [local for local in locais if local.get("uf")]
    if len(locais_com_uf) == 1:
        uf = str(locais_com_uf[0]["uf"])
        origem = "sede" if uf == uf_sede else "informado"
        return [{"uf": uf, "valor": total_decimal, "origem_uf": origem}]
    if uf_sede:
        return [{"uf": uf_sede, "valor": total_decimal, "origem_uf": "sede"}]
    return []
