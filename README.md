# Simulador de crédito — Price x SAC, CET e amortização antecipada

[![CI](https://github.com/soumelho/simulador-credito/actions/workflows/ci.yml/badge.svg)](https://github.com/soumelho/simulador-credito/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[Read in English](README-en.md)

Compara o custo total de um crédito nos sistemas **Price** (parcela fixa)
e **SAC** (amortização fixa, parcela decrescente), com valores em
`Decimal` arredondados para centavos em cada parcela — como em um boleto
real. A última parcela absorve o resíduo de arredondamento e zera o saldo.

O diferencial está no que vem além da comparação básica:

- **CET com IOF** — o custo efetivo total que o banco é obrigado a
  informar: IOF (0,38% fixo + 0,0082% ao dia sobre o principal de cada
  parcela, pelos dias até o vencimento, teto de 365 dias), tarifa de
  cadastro e seguro, com a taxa interna resolvida por bisseção em
  `Decimal`. Um crédito anunciado a 1% a.m. custa, com IOF, 1,32% a.m.
  — 17,08% a.a.
- **Amortização antecipada** — simula um pagamento extra num mês e
  mostra quantos meses e quantos reais de juros ele economiza.
- **Relatório HTML** — resumo, CET, gráfico SVG da evolução do saldo
  devedor e as duas tabelas, num arquivo único sem dependências.
- **Exportação** do cronograma em CSV e do resumo em JSON.

## Resultado de exemplo

R$ 10.000 a 1% a.m. em 12x:

| Sistema | 1ª parcela | Última parcela | Juros | Total pago |
| ------- | ---------- | -------------- | ----- | ---------- |
| Price | R$ 888,49 | R$ 888,47 | R$ 661,86 | R$ 10.661,86 |
| SAC | R$ 933,33 | R$ 841,70 | R$ 650,00 | R$ 10.650,00 |

CET (Price): IOF R$ 200,82 · valor líquido R$ 9.799,18 ·
1,32% a.m. / 17,08% a.a.

Relatório completo, sem precisar rodar nada:
[relatorio-exemplo.html](https://soumelho.github.io/simulador-credito/relatorio-exemplo.html)

## Como rodar

```bash
pip install .
simulador 10000 0.01 12
# Valor: R$ 10.000,00 | taxa 1,00% a.m. | 12x | efetiva anual: 12,68%
# PRICE: 1ª parcela R$ 888,49 | juros R$ 661,86 | total R$ 10.661,86
# SAC: 1ª parcela R$ 933,33 | juros R$ 650,00 | total R$ 10.650,00

simulador 10000 0.01 12 --cet
# CET: IOF R$ 200,82 | líquido R$ 9.799,18 | CET 1,32% a.m. / 17,08% a.a.

simulador 10000 0.01 12 --cet --tarifa 50
# CET: IOF R$ 200,82 | líquido R$ 9.749,18 | CET 1,40% a.m. / 18,22% a.a.
# (com tarifa de cadastro de R$ 50,00)

simulador 10000 0.01 12 --extra 2000 --mes-extra 6
# Antecipação (PRICE): R$ 2.000,00 na 6ª parcela | 10x em vez de 12x |
# juros economizados R$ 107,52

simulador 10000 0.01 12 --cet --html relatorio.html --csv cronograma.csv
```

Sem dependências externas — só Python 3.10+ (stdlib). Sem `python -m`:
o `pyproject.toml` instala o comando `simulador`.

## Decisões técnicas

- **Decimal, não float.** Dinheiro é arredondado para centavos em cada
  parcela, como num boleto real. Com float, o erro de representação
  binária se acumularia ao longo do cronograma e o saldo final não
  fecharia em R$ 0,00.
- **Bisseção para a taxa interna.** O CET mensal é a taxa que iguala o
  valor presente das parcelas ao valor líquido recebido. Como o valor
  presente cai monotonicamente com a taxa, a bisseção em `Decimal`
  converge sempre para a raiz — sem depender de chute inicial, como
  Newton exigiria.
- **Última parcela absorve o resíduo.** Cada parcela é arredondada para
  centavos; na última, a amortização é o saldo restante exato. Assim a
  soma das amortizações é sempre o valor do crédito e o saldo final é
  sempre R$ 0,00.
- **IOF pela regra do decreto.** O IOF diário incide sobre o principal
  de cada parcela, multiplicado pelos dias até o seu vencimento
  (Decreto 6.306/2007), com teto de 365 dias. As alíquotas são
  parâmetros de `cet()` e de `iof()`; os valores padrão foram
  conferidos em 2026-12-07 — se um decreto mudá-las, passam-se os
  novos valores, sem editar o código.

## Testes e qualidade

```bash
python -m unittest discover -s tests -v
ruff check .
coverage run -m unittest discover -s tests && coverage report -m
```

Testes cobrem: valores conhecidos (Price R$ 888,49 para R$ 10.000 a 1% a.m.
em 12x), saldo zerado ao fim, soma das amortizações igual ao valor,
parcelas SAC decrescentes, SAC mais barato em juros que Price no mesmo
crédito, IOF de parcela única calculado à mão (R$ 62,60), IOF
parametrizável, CET conferido contra implementação independente em
float, antecipação encurtando o prazo sem saldo negativo, exports
CSV/JSON/HTML, saídas da CLI e entradas inválidas. O CI exige cobertura
mínima de 90% e roda testes, `ruff` e cobertura em Python 3.10, 3.11
e 3.12.

## Uso como biblioteca

```python
from simulador.credito import comparar
from simulador.cet import cet
from simulador.antecipacao import simular_antecipacao
from simulador.relatorio import gerar_html

comparar(10000, "0.01", 12)["price"]["total_juros"]  # Decimal("661.86")
cet(10000, "0.01", 12)["cet_anual"]                  # Decimal("17.08")
simular_antecipacao(10000, "0.01", 12, 2000, 6)["meses_economizados"]  # 2
```

## Licença

MIT — veja [LICENSE](LICENSE).
