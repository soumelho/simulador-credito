"""Amortização antecipada: pagar a mais numa parcela e encurtar o crédito.

Regra usada (a mais comum nos bancos): o valor extra abate o saldo
devedor e a parcela continua a mesma — o prazo encurta. O retorno
mostra quantos meses e quantos reais de juros a antecipação economiza.

Exemplo: R$ 10.000 a 1% a.m. em 12x no Price, com R$ 2.000 extras
na 6ª parcela, quita meses antes e corta parte relevante dos juros.
"""

from __future__ import annotations

from decimal import Decimal

from .credito import (
    _dinheiro,
    _validar,
    parcela_price,
    tabela_price,
    tabela_sac,
    total_juros,
    total_pago,
)


def simular_antecipacao(valor: Decimal | str | int, taxa_mensal: Decimal | str,
                        parcelas: int, extra: Decimal | str | int,
                        mes_extra: int, sistema: str = "price") -> dict:
    """Simula um pagamento extra no mês `mes_extra` (1 = primeira parcela)."""
    valor, taxa, n = _validar(valor, taxa_mensal, parcelas)
    extra = Decimal(str(extra))
    if extra <= 0:
        raise ValueError("extra deve ser maior que zero")
    if not 1 <= mes_extra <= n:
        raise ValueError("mes_extra deve estar entre 1 e o número de parcelas")
    if sistema not in ("price", "sac"):
        raise ValueError("sistema deve ser 'price' ou 'sac'")

    original = tabela_price(valor, taxa, n) if sistema == "price" else tabela_sac(valor, taxa, n)
    juros_original = total_juros(original)
    total_original = total_pago(original)

    pmt = parcela_price(valor, taxa, n) if sistema == "price" else None
    amortizacao_fixa = _dinheiro(valor / n) if sistema == "sac" else None

    saldo = valor
    tabela: list[dict] = []
    numero = 0
    while saldo > 0:
        numero += 1
        juros = _dinheiro(saldo * taxa)
        if sistema == "price":
            amortizacao = saldo if numero == n else _dinheiro(pmt - juros)
            parcela = _dinheiro(juros + amortizacao)
        else:
            amortizacao = saldo if numero == n else amortizacao_fixa
            parcela = _dinheiro(juros + amortizacao)
        # Com o prazo encurtado, a última parcela pode ser menor que a
        # parcela cheia: a amortização nunca passa do saldo restante.
        if amortizacao > saldo:
            amortizacao = saldo
            parcela = _dinheiro(juros + amortizacao)
        saldo = _dinheiro(saldo - amortizacao)
        extra_aplicado = Decimal(0)
        if numero == mes_extra and saldo > 0:
            extra_aplicado = min(extra, saldo)
            saldo = _dinheiro(saldo - extra_aplicado)
        tabela.append(
            {
                "parcela": numero,
                "valor": parcela,
                "juros": juros,
                "amortizacao": amortizacao,
                "extra": _dinheiro(extra_aplicado),
                "saldo": saldo,
            }
        )
        if numero > n * 2:  # trava de segurança: nunca deveria acontecer
            raise RuntimeError("simulação não convergiu")

    juros_novo = total_juros(tabela)
    extra_total = sum((linha["extra"] for linha in tabela), Decimal(0))
    return {
        "sistema": sistema,
        "tabela": tabela,
        "parcelas_original": n,
        "parcelas_novo": len(tabela),
        "meses_economizados": n - len(tabela),
        "juros_original": juros_original,
        "juros_novo": juros_novo,
        "juros_economizados": _dinheiro(juros_original - juros_novo),
        "extra_total": _dinheiro(extra_total),
        "total_pago": _dinheiro(total_pago(tabela) + extra_total),
        "total_original": total_original,
    }
