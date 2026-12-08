"""CET (Custo Efetivo Total) de um crédito, com IOF e tarifas.

O CET é o que o banco é obrigado a informar e o que quase nenhum
simulador de brinquedo calcula: não basta a taxa nominal — entram
IOF, tarifa de cadastro e seguro. O CET mensal é a taxa interna do
fluxo de caixa (valor líquido recebido hoje versus parcelas pagas),
resolvida por bisseção em Decimal.

IOF (Decreto 6.306/2007; alíquotas conferidas em 2026-12-07):
o IOF diário incide sobre o principal de cada parcela, multiplicado
pelos dias até o seu vencimento — não sobre o saldo devedor total.
Cada parcela i, com principal P_i e vencimento em 30*i dias, contribui
com P_i x 0,0082% x min(30*i, 365). Somado ao fixo de 0,38% sobre o
valor do crédito, isso é o IOF total. (Sobre o saldo devedor, mês a
mês, o resultado é o mesmo — é a mesma soma reagrupada — mas a base
por parcela é a regra do decreto.)

As alíquotas são parâmetros com os valores conferidos como padrão:
se um decreto mudar a alíquota, passe os novos valores a `cet()` ou
a `iof()` em vez de editar o código.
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

# Alíquotas do IOF para operações de crédito (Decreto 6.306/2007).
# Conferidas em 2026-12-07. Se mudarem por decreto, passe os novos
# valores como argumentos de `cet()` ou `iof()`.
IOF_ALIQUOTA_FIXA = Decimal("0.0038")      # 0,38% sobre o valor do crédito
IOF_ALIQUOTA_DIARIA = Decimal("0.000082")  # 0,0082% ao dia
IOF_DIAS_POR_PARCELA = 30
IOF_DIAS_MAXIMO = 365
IOF_CONFERIDO_EM = "2026-12-07"


def iof(tabela: list[dict], valor: Decimal | str | int,
        aliquota_fixa: Decimal | str = IOF_ALIQUOTA_FIXA,
        aliquota_diaria: Decimal | str = IOF_ALIQUOTA_DIARIA,
        dias_maximo: int = IOF_DIAS_MAXIMO) -> Decimal:
    """IOF total: fixo + diário sobre o principal de cada parcela.

    A parcela i vence em 30*i dias; o diário é o principal dela vezes
    a alíquota diária vezes esses dias, com teto de `dias_maximo`.
    """
    valor = Decimal(str(valor))
    aliquota_fixa = Decimal(str(aliquota_fixa))
    aliquota_diaria = Decimal(str(aliquota_diaria))
    fixo = valor * aliquota_fixa
    diario = Decimal(0)
    for numero, linha in enumerate(tabela, start=1):
        dias = min(IOF_DIAS_POR_PARCELA * numero, dias_maximo)
        diario += linha["amortizacao"] * aliquota_diaria * dias
    return _dinheiro(fixo + diario)


def _valor_presente(parcelas: list[Decimal], taxa: Decimal) -> Decimal:
    return sum(
        (valor / (1 + taxa) ** mes for mes, valor in enumerate(parcelas, 1)),
        Decimal(0),
    )


def _taxa_interna_mensal(valor_liquido: Decimal, parcelas: list[Decimal]) -> Decimal:
    """Taxa mensal r tal que o valor presente das parcelas é o valor líquido.

    Bisseção em Decimal: o valor presente cai monotonicamente com r,
    então o intervalo [0, 100% a.m.] sempre contém a raiz quando o
    total pago é maior que o valor líquido.
    """
    if valor_liquido <= 0:
        raise ValueError("valor líquido deve ser maior que zero")
    if _valor_presente(parcelas, Decimal(0)) <= valor_liquido:
        raise ValueError("parcelas não cobrem o valor líquido")
    baixo, alto = Decimal(0), Decimal(1)
    for _ in range(200):
        meio = (baixo + alto) / 2
        if _valor_presente(parcelas, meio) > valor_liquido:
            baixo = meio
        else:
            alto = meio
    return (baixo + alto) / 2


def cet(valor: Decimal | str | int, taxa_mensal: Decimal | str,
        parcelas: int, sistema: str = "price",
        tarifa: Decimal | str = Decimal(0),
        seguro: Decimal | str = Decimal(0),
        aliquota_iof_fixa: Decimal | str = IOF_ALIQUOTA_FIXA,
        aliquota_iof_diaria: Decimal | str = IOF_ALIQUOTA_DIARIA,
        iof_dias_maximo: int = IOF_DIAS_MAXIMO) -> dict:
    """CET de um crédito: IOF, valor líquido e taxas efetivas mensais/anuais.

    `tarifa` (ex.: tarifa de cadastro) e `seguro` (ex.: prestamista)
    são valores totais descontados do valor liberado, como o IOF.
    As alíquotas do IOF seguem o Decreto 6.306/2007, conferidas em
    2026-12-07; passe outros valores se um decreto mudá-las.
    """
    valor, taxa, n = _validar(valor, taxa_mensal, parcelas)
    tarifa = Decimal(str(tarifa))
    seguro = Decimal(str(seguro))
    if tarifa < 0 or seguro < 0:
        raise ValueError("tarifa e seguro não podem ser negativos")
    tabela = tabela_price(valor, taxa, n) if sistema == "price" else tabela_sac(valor, taxa, n)
    valor_iof = iof(tabela, valor, aliquota_iof_fixa, aliquota_iof_diaria, iof_dias_maximo)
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
