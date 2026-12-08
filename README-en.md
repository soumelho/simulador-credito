# Credit simulator — Price vs SAC, CET and early payoff

[Leia em português](README.md)

Compares the total cost of a loan under the **Price** (fixed installment)
and **SAC** (fixed amortization, decreasing installment) systems, using
`Decimal` rounded to cents on every installment — like a real payment
slip. The last installment absorbs the rounding residue and zeroes the
balance.

Beyond the basic comparison:

- **CET with IOF** — the effective total cost banks must disclose in
  Brazil: IOF tax (0.38% flat + 0.0082% per day on each installment's
  principal, by the days to its maturity, capped at 365 days), fees and
  insurance, with the internal rate solved by bisection in `Decimal`.
  A loan advertised at 1% per month costs, with IOF, 1.32% per month —
  17.08% per year.
- **Early payoff** — simulates an extra payment in a given month and
  shows how many months and how much interest it saves.
- **HTML report** — summary, CET, an SVG chart of the outstanding
  balance and both schedules, in a single dependency-free file.
  [Example report](https://soumelho.github.io/simulador-credito/relatorio-exemplo.html)
- **Export** of the schedule to CSV and the summary to JSON.

## Quickstart

```bash
pip install .
simulador 10000 0.01 12
# PRICE: 1st installment R$ 888.49 | interest R$ 661.86 | total R$ 10661.86
# SAC: 1st installment R$ 933.33 | interest R$ 650.00 | total R$ 10650.00

simulador 10000 0.01 12 --cet --tarifa 50
# CET: IOF R$ 200.82 | net R$ 9749.18 | CET 1.40% p.m. / 18.22% p.a.

simulador 10000 0.01 12 --extra 2000 --mes-extra 6
# Early payoff (PRICE): R$ 2000 on the 6th installment | 10x instead of 12x |
# interest saved R$ 107.52
```

No external dependencies — Python 3.10+ stdlib only.

## Tests

```bash
python -m unittest discover -s tests -v
ruff check .
coverage run -m unittest discover -s tests && coverage report -m
```

35 tests, 96% coverage. CI runs tests, `ruff` and coverage on Python 3.10, 3.11 and 3.12.

## License

MIT — see [LICENSE](LICENSE).
