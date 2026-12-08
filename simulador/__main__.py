"""CLI: python -m simulador <valor> <taxa_mensal> <parcelas> [opções].

Exemplos:
    python -m simulador 10000 0.01 12
    python -m simulador 10000 0.01 12 --cet --tarifa 50
    python -m simulador 10000 0.01 12 --extra 2000 --mes-extra 6
    python -m simulador 10000 0.01 12 --csv cronograma.csv --html relatorio.html
"""

import argparse
import sys

from .antecipacao import simular_antecipacao
from .cet import cet
from .credito import comparar, tabela_price, tabela_sac, taxa_efetiva_anual
from .relatorio import (
    exportar_csv,
    exportar_json,
    formatar_brl,
    formatar_numero,
    gerar_html,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="simulador",
        description="Simulador de crédito: Price x SAC, CET com IOF e amortização antecipada.",
    )
    parser.add_argument("valor", help="valor do crédito, ex.: 10000")
    parser.add_argument("taxa_mensal", help="taxa mensal, ex.: 0.01 para 1% a.m.")
    parser.add_argument("parcelas", type=int, help="número de parcelas")
    parser.add_argument("--cet", action="store_true", help="mostra o CET com IOF")
    parser.add_argument("--tarifa", default="0", help="tarifa de cadastro (R$)")
    parser.add_argument("--seguro", default="0", help="seguro prestamista (R$)")
    parser.add_argument("--extra", default=None, help="valor extra para amortizar (R$)")
    parser.add_argument("--mes-extra", type=int, default=None,
                        help="mês em que o valor extra é pago (1 = 1ª parcela)")
    parser.add_argument("--sistema", choices=["price", "sac"], default="price",
                        help="sistema da amortização antecipada (padrão: price)")
    parser.add_argument("--csv", default=None, help="exporta o cronograma Price em CSV")
    parser.add_argument("--json", default=None, help="exporta o resumo em JSON")
    parser.add_argument("--html", default=None, help="gera relatório HTML com gráfico")
    args = parser.parse_args(argv)
    if args.extra is not None and args.mes_extra is None:
        parser.error("--extra exige --mes-extra")

    resultado = comparar(args.valor, args.taxa_mensal, args.parcelas)
    print(
        f"Valor: {formatar_brl(resultado['valor'])} | "
        f"taxa {formatar_numero(resultado['taxa_mensal'] * 100)}% a.m. "
        f"| {resultado['parcelas']}x | efetiva anual: "
        f"{formatar_numero(taxa_efetiva_anual(args.taxa_mensal))}%"
    )
    for sistema in ("price", "sac"):
        dados = resultado[sistema]
        print(
            f"{sistema.upper()}: 1ª parcela {formatar_brl(dados['primeira_parcela'])} | "
            f"juros {formatar_brl(dados['total_juros'])} | "
            f"total {formatar_brl(dados['total_pago'])}"
        )

    cet_info = None
    if args.cet:
        cet_info = cet(args.valor, args.taxa_mensal, args.parcelas,
                       tarifa=args.tarifa, seguro=args.seguro)
        print(
            f"CET: IOF {formatar_brl(cet_info['iof'])} | "
            f"líquido {formatar_brl(cet_info['valor_liquido'])} | "
            f"CET {formatar_numero(cet_info['cet_mensal'])}% a.m. / "
            f"{formatar_numero(cet_info['cet_anual'])}% a.a."
        )

    if args.extra is not None:
        sim = simular_antecipacao(args.valor, args.taxa_mensal, args.parcelas,
                                  args.extra, args.mes_extra, args.sistema)
        print(
            f"Antecipação ({args.sistema.upper()}): "
            f"{formatar_brl(args.extra)} na {args.mes_extra}ª parcela | "
            f"{sim['parcelas_novo']}x em vez de {sim['parcelas_original']}x | "
            f"juros economizados {formatar_brl(sim['juros_economizados'])}"
        )

    if args.csv:
        exportar_csv(tabela_price(args.valor, args.taxa_mensal, args.parcelas), args.csv)
        print(f"CSV: {args.csv}")
    if args.json:
        exportar_json(resultado, args.json)
        print(f"JSON: {args.json}")
    if args.html:
        gerar_html(resultado,
                   tabela_price(args.valor, args.taxa_mensal, args.parcelas),
                   tabela_sac(args.valor, args.taxa_mensal, args.parcelas),
                   cet_info, args.html)
        print(f"HTML: {args.html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
