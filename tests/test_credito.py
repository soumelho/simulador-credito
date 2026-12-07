"""Testes do simulador de crédito (stdlib unittest, sem dependências).

Valores de referência conferidos por cálculo independente:
R$ 10.000, 1% a.m., 12x -> Price R$ 888,49; SAC 1ª R$ 933,33.
"""

import unittest
from decimal import Decimal

from simulador.credito import (
    comparar,
    parcela_price,
    tabela_price,
    tabela_sac,
    taxa_efetiva_anual,
    total_juros,
    total_pago,
)

D = Decimal


class TestPrice(unittest.TestCase):
    def test_parcela_conhecida(self):
        self.assertEqual(parcela_price(10000, "0.01", 12), D("888.49"))

    def test_taxa_zero_e_parcela_fixa(self):
        tabela = tabela_price(1000, "0", 3)
        self.assertEqual([linha["valor"] for linha in tabela],
                         [D("333.33"), D("333.33"), D("333.34")])
        self.assertEqual(total_pago(tabela), D("1000.00"))

    def test_saldo_zera_e_amortizacao_soma_valor(self):
        tabela = tabela_price(10000, "0.01", 12)
        self.assertEqual(tabela[-1]["saldo"], D("0.00"))
        soma = sum((linha["amortizacao"] for linha in tabela), D("0"))
        self.assertEqual(soma, D("10000.00"))
        self.assertEqual(total_juros(tabela), D("661.86"))

    def test_parcela_unica(self):
        tabela = tabela_price(500, "0.02", 1)
        self.assertEqual(tabela[0]["valor"], D("510.00"))
        self.assertEqual(tabela[0]["saldo"], D("0.00"))


class TestSac(unittest.TestCase):
    def test_primeira_e_ultima_parcela(self):
        tabela = tabela_sac(10000, "0.01", 12)
        self.assertEqual(tabela[0]["valor"], D("933.33"))
        # Última amortização absorve o resíduo do arredondamento
        # (833,33 x 11 = 9.166,63; resta 833,37), por isso 841,70.
        self.assertEqual(tabela[-1]["valor"], D("841.70"))
        self.assertEqual(tabela[-1]["saldo"], D("0.00"))

    def test_parcelas_decrescentes(self):
        valores = [linha["valor"] for linha in tabela_sac(10000, "0.01", 12)]
        self.assertEqual(valores, sorted(valores, reverse=True))

    def test_juros_total_menor_que_price(self):
        sac = tabela_sac(10000, "0.01", 12)
        price = tabela_price(10000, "0.01", 12)
        self.assertEqual(total_juros(sac), D("650.00"))
        self.assertLess(total_juros(sac), total_juros(price))


class TestCompararETaxa(unittest.TestCase):
    def test_comparar_resumo(self):
        resultado = comparar(10000, "0.01", 12)
        self.assertEqual(resultado["price"]["primeira_parcela"], D("888.49"))
        self.assertEqual(resultado["sac"]["primeira_parcela"], D("933.33"))
        self.assertEqual(resultado["sac"]["total_juros"], D("650.00"))

    def test_taxa_efetiva_anual(self):
        # 1% a.m. -> (1,01)^12 - 1 = 12,68% a.a.
        self.assertEqual(taxa_efetiva_anual("0.01"), D("12.68"))
        self.assertEqual(taxa_efetiva_anual("0"), D("0.00"))

    def test_entradas_invalidas(self):
        for args in [(0, "0.01", 12), (-100, "0.01", 12),
                     (1000, "-0.01", 12), (1000, "0.01", 0)]:
            with self.assertRaises(ValueError, msg=str(args)):
                parcela_price(*args)


if __name__ == "__main__":
    unittest.main()
