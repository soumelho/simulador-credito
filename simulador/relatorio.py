"""Exportação do cronograma (CSV/JSON) e relatório HTML autocontido.

O HTML não depende de internet nem de biblioteca externa: o gráfico
de evolução do saldo devedor é um SVG gerado aqui, e a tabela traz
parcela, juros, amortização e saldo. É o arquivo que o usuário pode
anexar ou abrir no navegador para comparar Price e SAC de um golpe.
"""

from __future__ import annotations

import csv
import json
from decimal import Decimal
from pathlib import Path


def formatar_brl(valor: Decimal) -> str:
    """R$ 10.000,00 — formato brasileiro, com separador de milhar."""
    texto = f"{Decimal(str(valor)):,.2f}"  # 10,000.00
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_numero(valor: Decimal) -> str:
    """12,68 — duas casas decimais com vírgula, para taxas e percentuais."""
    return f"{Decimal(str(valor)):.2f}".replace(".", ",")


def exportar_csv(tabela: list[dict], caminho: str | Path) -> Path:
    caminho = Path(caminho)
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=["parcela", "valor", "juros", "amortizacao", "saldo"],
        )
        escritor.writeheader()
        for linha in tabela:
            escritor.writerow({k: linha[k] for k in escritor.fieldnames})
    return caminho


def exportar_json(dados: dict, caminho: str | Path) -> Path:
    caminho = Path(caminho)
    with caminho.open("w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=2, ensure_ascii=False, default=str)
    return caminho


def _svg_saldo(price: list[dict], sac: list[dict]) -> str:
    """Gráfico de linhas: saldo devedor ao longo das parcelas."""
    largura, altura, margem = 560, 220, 30
    maximo = max(
        (linha["saldo"] for linha in price + sac), default=Decimal(0)
    )
    if maximo == 0:
        maximo = Decimal(1)
    n = max(len(price), len(sac), 1)

    def pontos(tabela: list[dict]) -> str:
        pts = []
        for i, linha in enumerate(tabela):
            x = margem + (largura - 2 * margem) * i / max(n - 1, 1)
            y = altura - margem - (altura - 2 * margem) * float(linha["saldo"] / maximo)
            pts.append(f"{x:.1f},{y:.1f}")
        return " ".join(pts)

    return f"""<svg viewBox="0 0 {largura} {altura}" width="100%" role="img"
      aria-label="Evolução do saldo devedor">
      <rect x="0" y="0" width="{largura}" height="{altura}" fill="#f8fafc"/>
      <line x1="{margem}" y1="{altura - margem}" x2="{largura - margem}" y2="{altura - margem}" stroke="#94a3b8"/>
      <line x1="{margem}" y1="{margem}" x2="{margem}" y2="{altura - margem}" stroke="#94a3b8"/>
      <polyline points="{pontos(price)}" fill="none" stroke="#2563eb" stroke-width="2"/>
      <polyline points="{pontos(sac)}" fill="none" stroke="#dc2626" stroke-width="2"/>
      <text x="{margem}" y="18" font-size="12" fill="#334155">Saldo devedor — Price (azul) x SAC (vermelho)</text>
    </svg>"""


def gerar_html(resultado: dict, price: list[dict], sac: list[dict],
               cet_info: dict | None, caminho: str | Path) -> Path:
    """Relatório HTML com resumo, CET, gráfico e tabelas dos dois sistemas."""
    caminho = Path(caminho)
    valor = resultado["valor"]
    taxa = resultado["taxa_mensal"] * 100

    def linhas(tabela: list[dict]) -> str:
        return "\n".join(
            "<tr><td>{}</td><td>{}</td><td>{}</td>"
            "<td>{}</td><td>{}</td></tr>".format(
                linha["parcela"],
                formatar_brl(linha["valor"]),
                formatar_brl(linha["juros"]),
                formatar_brl(linha["amortizacao"]),
                formatar_brl(linha["saldo"]),
            )
            for linha in tabela
        )

    cet_bloco = ""
    if cet_info:
        cet_bloco = (
            "<h2>CET</h2><ul>"
            f"<li>IOF: {formatar_brl(cet_info['iof'])}</li>"
            f"<li>Valor líquido recebido: {formatar_brl(cet_info['valor_liquido'])}</li>"
            f"<li>CET mensal: {formatar_numero(cet_info['cet_mensal'])}% a.m.</li>"
            f"<li>CET anual: {formatar_numero(cet_info['cet_anual'])}% a.a.</li>"
            "</ul>"
        )

    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Simulação de crédito — {formatar_brl(valor)}</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;
padding:0 1rem;color:#1e293b}}
table{{border-collapse:collapse;width:100%;margin:1rem 0}}
th,td{{border:1px solid #cbd5e1;padding:.35rem .5rem;text-align:right}}
th:first-child,td:first-child{{text-align:center}}
h1{{font-size:1.4rem}}h2{{font-size:1.1rem;margin-top:2rem}}
</style></head><body>
<h1>Simulação de crédito</h1>
<p>Valor: <strong>{formatar_brl(valor)}</strong> · taxa nominal {formatar_numero(taxa)}% a.m. ·
{resultado['parcelas']} parcelas · taxa efetiva anual
{formatar_numero(resultado['taxa_efetiva_anual'])}% a.a.</p>
<h2>Resumo</h2>
<ul>
<li>Price — 1ª parcela {formatar_brl(resultado['price']['primeira_parcela'])} ·
juros {formatar_brl(resultado['price']['total_juros'])} ·
total {formatar_brl(resultado['price']['total_pago'])}</li>
<li>SAC — 1ª parcela {formatar_brl(resultado['sac']['primeira_parcela'])} ·
última {formatar_brl(resultado['sac']['ultima_parcela'])} ·
juros {formatar_brl(resultado['sac']['total_juros'])} ·
total {formatar_brl(resultado['sac']['total_pago'])}</li>
</ul>
{cet_bloco}
<h2>Evolução do saldo devedor</h2>
{_svg_saldo(price, sac)}
<h2>Price</h2>
<table><tr><th>#</th><th>Parcela</th><th>Juros</th><th>Amortização</th>
<th>Saldo</th></tr>{linhas(price)}</table>
<h2>SAC</h2>
<table><tr><th>#</th><th>Parcela</th><th>Juros</th><th>Amortização</th>
<th>Saldo</th></tr>{linhas(sac)}</table>
<p><small>Gerado pelo simulador de crédito — valores em Decimal,
arredondados para centavos por parcela. O CET usa IOF de 0,38% +
0,0082% ao dia sobre o principal de cada parcela, pelos dias até o
vencimento (teto de 365 dias). Alíquotas conferidas em 2026-12-07
(Decreto 6.306/2007).</small></p>
</body></html>"""
    caminho.write_text(pagina, encoding="utf-8")
    return caminho
