"""CET (Custo Efetivo Total) de um crédito, com IOF e tarifas.

O CET é o que o banco é obrigado a informar e o que quase nenhum
simulador de brinquedo calcula: não basta a taxa nominal — entram
IOF (0,38% fixo + 0,0082% ao dia sobre o saldo devedor, teto de 365
dias), tarifa de cadastro e seguro. O CET mensal é a taxa interna do
fluxo de caixa (valor líquido recebido hoje versus parcelas pagas),
resolvida por bisseção em Decimal.

Aproximação documentada: o IOF diário é calculado sobre o saldo
devedor no início de cada mês, com meses de 30 dias — o mesmo critério
que as calculadoras de CET usam para simulação. Não é o cálculo
dia a dia do banco, que depende da data exata de cada parcela.
"""

from __future__ import annotations

from decimal import Decimal

from .credito import (
    _dinheiro,
    _validar,
    tabela_price,
    tabela_sac,
    total_pago,
)

IOF_FIXO = Decimal("0.0038")       # 0,38% sobre o valor do crédito
IOF_DIARIO = Decimal("0.000082")   # 0,0082% ao dia sobre o saldo devedor
DIAS_MES = 30
DIAS_MAX_IOF = 365


def iof(tabela: list[dict], valor) -> Decimal:
    """IOF total: fixo + diário sobre o saldo devedor de cada mês."""
    valor = Decimal(str(valor))
    fixo = valor * IOF_FIXO
    diario = Decimal("0")
    dias = 0
    saldo = valor
    for linha in tabela:
        dias_mes = min(DIAS_MES, DIAS_MAX_IOF - dias)
        if dias_mes <= 0:
            break
        diario += saldo * IOF_DIARIO * dias_mes
        dias += dias_mes
        saldo = linha["saldo"]
    return _dinheiro(fixo + diario)


def _valor_presente(parcelas: list[Decimal], taxa: Decimal) -> Decimal:
    return sum(
        (valor / (1 + taxa) ** mes for mes, valor in enumerate(parcelas, 1)),
        Decimal("0"),
    )


def _taxa_interna_mensal(valor_liquido: Decimal, parcelas: list[Decimal]) -> Decimal:
    """Taxa mensal r tal que o valor presente das parcelas é o valor líquido.

    Bisseção em Decimal: o valor presente cai monotonicamente com r,
    então o intervalo [0, 100% a.m.] sempre contém a raiz quando o
    total pago é maior que o valor líquido.
    """
    if valor_liquido <= 0:
        raise ValueError("valor líquido deve ser maior que zero")
    if _valor_presente(parcelas, Decimal("0")) <= valor_liquido:
        raise ValueError("parcelas não cobrem o valor líquido")
    baixo, alto = Decimal("0"), Decimal("1")
    for _ in range(200):
        meio = (baixo + alto) / 2
        if _valor_presente(parcelas, meio) > valor_liquido:
            baixo = meio
        else:
            alto = meio
    return (baixo + alto) / 2


def cet(valor, taxa_mensal, parcelas: int, sistema: str = "price",
        tarifa: Decimal = Decimal("0"), seguro: Decimal = Decimal("0")) -> dict:
    """CET de um crédito: IOF, valor líquido e taxas efetivas mensais/anuais.

    `tarifa` (ex.: tarifa de cadastro) e `seguro` (ex.: prestamista)
    são valores totais descontados do valor liberado, como o IOF.
    """
    valor, taxa, n = _validar(valor, taxa_mensal, parcelas)
    tarifa = Decimal(str(tarifa))
    seguro = Decimal(str(seguro))
    if tarifa < 0 or seguro < 0:
        raise ValueError("tarifa e seguro não podem ser negativos")
    tabela = tabela_price(valor, taxa, n) if sistema == "price" else tabela_sac(valor, taxa, n)
    valor_iof = iof(tabela, valor)
    liquido = _dinheiro(valor - valor_iof - tarifa - seguro)
    if liquido <= 0:
        raise ValueError("IOF, tarifa e seguro consomem o valor do crédito")
    valores = [linha["valor"] for linha in tabela]
    mensal = _taxa_interna_mensal(liquido, valores)
    anual = (1 + mensal) ** 12 - 1
    return {
        "sistema": sistema,
        "valor": valor,
        "iof": valor_iof,
        "tarifa": _dinheiro(tarifa),
        "seguro": _dinheiro(seguro),
        "valor_liquido": liquido,
        "total_pago": total_pago(tabela),
        "cet_mensal": _dinheiro(mensal * 100),
        "cet_anual": _dinheiro(anual * 100),
    }
