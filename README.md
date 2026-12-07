# Simulador de crédito — Price x SAC, CET e amortização antecipada

Compara o custo total de um crédito nos sistemas **Price** (parcela fixa)
e **SAC** (amortização fixa, parcela decrescente), com valores em
`Decimal` arredondados para centavos em cada parcela — como em um boleto
real. A última parcela absorve o resíduo de arredondamento e zera o saldo.

O diferencial está no que vem além da comparação básica:

- **CET com IOF** — o custo efetivo total que o banco é obrigado a
  informar: IOF (0,38% fixo + 0,0082% ao dia sobre o saldo devedor,
  teto de 365 dias), tarifa de cadastro e seguro, com a taxa interna
  resolvida por bisseção em `Decimal`. Um crédito anunciado a 1% a.m.
  custa, com IOF, 1,40% a.m. — 18,22% a.a.
- **Amortização antecipada** — simula um pagamento extra num mês e
  mostra quantos meses e quantos reais de juros ele economiza.
- **Relatório HTML** — resumo, CET, gráfico SVG da evolução do saldo
  devedor e as duas tabelas, num arquivo único sem dependências.
- **Exportação** do cronograma em CSV e do resumo em JSON.

## Como rodar

```bash
python -m simulador 10000 0.01 12
# Valor: R$ 10000 | taxa 1.00% a.m. | 12x | efetiva anual: 12.68%
# PRICE: 1ª parcela R$ 888.49 | juros R$ 661.86 | total R$ 10661.86
# SAC: 1ª parcela R$ 933.33 | juros R$ 650.00 | total R$ 10650.00

python -m simulador 10000 0.01 12 --cet --tarifa 50
# CET: IOF R$ 200.82 | líquido R$ 9749.18 | CET 1.40% a.m. / 18.22% a.a.

python -m simulador 10000 0.01 12 --extra 2000 --mes-extra 6
# Antecipação (PRICE): R$ 2000 na 6ª parcela | 10x em vez de 12x |
# juros economizados R$ 107.52

python -m simulador 10000 0.01 12 --cet --html relatorio.html --csv cronograma.csv
```

Sem dependências externas — só Python 3.10+ (stdlib).

## Testes

```bash
python -m unittest discover -s tests -v
```

27 testes: valores conhecidos (Price R$ 888,49 para R$ 10.000 a 1% a.m.
em 12x), saldo zerado ao fim, soma das amortizações igual ao valor,
parcelas SAC decrescentes, SAC mais barato em juros que Price no mesmo
crédito, IOF de parcela única calculado à mão (R$ 62,60), CET conferido
contra implementação independente em float, antecipação encurtando o
prazo sem saldo negativo, exports CSV/JSON/HTML e entradas inválidas.

## Uso como biblioteca

```python
from simulador.credito import comparar
from simulador.cet import cet
from simulador.antecipacao import simular_antecipacao
from simulador.relatorio import gerar_html

comparar(10000, "0.01", 12)["price"]["total_juros"]  # Decimal("661.86")
cet(10000, "0.01", 12)["cet_anual"]                  # Decimal("18.22")
simular_antecipacao(10000, "0.01", 12, 2000, 6)["meses_economizados"]  # 2
```

## Publicar no GitHub

O repositório público já existe: https://github.com/soumelho/simulador-credito

Para enviar novas mudanças a partir do san-pc:

```bash
gh auth login   # só na primeira vez
./publicar.sh
```

## Por que este projeto

É o tipo de código que banco e fintech olham em entrevista: precisão
numérica com dinheiro, regra de negócio financeira real (CET/IOF, não
só Price e SAC), casos de borda cobertos por testes e saída que o
usuário final entende (relatório HTML, CSV, JSON).
