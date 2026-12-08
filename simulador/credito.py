"""Simulador de crédito: Price, SAC e custo efetivo.

Somente stdlib (Decimal): valores monetários são arredondados para
centavos em cada parcela, como em um boleto real, e a última parcela
absorve o resíduo de arredondamento para zerar o saldo.

Uso:
    python -m simulador 10000 0.01 12
    # valor R$ 10.000, taxa 1% a.m., 12 parcelas
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

CENTAVO = Decimal("0.01")


def _dinheiro(valor: Decimal) -> Decimal:
    return valor.quantize(CENTAVO, rounding=ROUND_HALF_UP)


def _validar(valor: Decimal | str | int, taxa_mensal: Decimal | str, parcelas: int) -> tuple[Decimal, Decimal, int]:
    valor = Decimal(str(valor))
    taxa_mensal = Decimal(str(taxa_mensal))
    if valor <= 0:
        raise ValueError("valor deve ser maior que zero")
    if taxa_mensal < 0:
        raise ValueError("taxa_mensal não pode ser negativa")
    if parcelas < 1:
        raise ValueError("parcelas deve ser ao menos 1")
    return valor, taxa_mensal, parcelas


def parcela_price(valor: Decimal | str | int, taxa_mensal: Decimal | str, parcelas: int) -> Decimal:
    """Parcela fixa do sistema Price (Tabela Price)."""
    valor, taxa, n = _validar(valor, taxa_mensal, parcelas)
    if taxa == 0:
        return _dinheiro(valor / n)
    fator = (1 + taxa) ** n
    pmt = valor * taxa * fator / (fator - 1)
    return _dinheiro(pmt)


def tabela_price(valor: Decimal | str | int, taxa_mensal: Decimal | str, parcelas: int) -> list[dict]:
    """Cronograma Price: parcela fixa, juros decrescentes."""
    valor, taxa, n = _validar(valor, taxa_mensal, parcelas)
    pmt = parcela_price(valor, taxa, n)
    saldo = valor
    tabela = []
    for numero in range(1, n + 1):
        juros = _dinheiro(saldo * taxa)
        if numero == n:
            amortizacao = saldo
            parcela = _dinheiro(juros + amortizacao)
        else:
            amortizacao = _dinheiro(pmt - juros)
            parcela = pmt
        saldo = _dinheiro(saldo - amortizacao)
        tabela.append(
            {
                "parcela": numero,
                "valor": parcela,
                "juros": juros,
                "amortizacao": amortizacao,
                "saldo": saldo,
            }
        )
    return tabela


def tabela_sac(valor: Decimal | str | int, taxa_mensal: Decimal | str, parcelas: int) -> list[dict]:
    """Cronograma SAC: amortização fixa, parcela decrescente."""
    valor, taxa, n = _validar(valor, taxa_mensal, parcelas)
    amortizacao_fixa = _dinheiro(valor / n)
    saldo = valor
    tabela = []
    for numero in range(1, n + 1):
        juros = _dinheiro(saldo * taxa)
        amortizacao = saldo if numero == n else amortizacao_fixa
        saldo = _dinheiro(saldo - amortizacao)
        tabela.append(
            {
                "parcela": numero,
                "valor": _dinheiro(juros + amortizacao),
                "juros": juros,
                "amortizacao": amortizacao,
                "saldo": saldo,
            }
        )
    return tabela


def total_juros(tabela: list[dict]) -> Decimal:
    return _dinheiro(sum((linha["juros"] for linha in tabela), Decimal(0)))


def total_pago(tabela: list[dict]) -> Decimal:
    return _dinheiro(sum((linha["valor"] for linha in tabela), Decimal(0)))


def taxa_efetiva_anual(taxa_mensal: Decimal | str) -> Decimal:
    """Taxa efetiva anual equivalente a uma taxa mensal, em %."""
    taxa = Decimal(str(taxa_mensal))
    if taxa < 0:
        raise ValueError("taxa_mensal não pode ser negativa")
    return _dinheiro(((1 + taxa) ** 12 - 1) * 100)


def comparar(valor: Decimal | str | int, taxa_mensal: Decimal | str, parcelas: int) -> dict:
    """Price x SAC lado a lado para o mesmo crédito."""
    price = tabela_price(valor, taxa_mensal, parcelas)
    sac = tabela_sac(valor, taxa_mensal, parcelas)
    return {
        "valor": Decimal(str(valor)),
        "taxa_mensal": Decimal(str(taxa_mensal)),
        "parcelas": parcelas,
        "taxa_efetiva_anual": taxa_efetiva_anual(taxa_mensal),
        "price": {
            "primeira_parcela": price[0]["valor"],
            "total_juros": total_juros(price),
            "total_pago": total_pago(price),
        },
        "sac": {
            "primeira_parcela": sac[0]["valor"],
            "ultima_parcela": sac[-1]["valor"],
            "total_juros": total_juros(sac),
            "total_pago": total_pago(sac),
        },
    }
