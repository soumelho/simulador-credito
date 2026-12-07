"""Testes da amortização antecipada."""

import unittest
from decimal import Decimal

from simulador.antecipacao import simular_antecipacao
from simulador.credito import total_pago

D = Decimal


class TestAntecipacao(unittest.TestCase):
    def test_price_encurta_prazo_e_corta_juros(self):
        sim = simular_antecipacao(10000, "0.01", 12, 2000, 6, "price")
        self.assertLess(sim["parcelas_novo"], 12)
        self.assertGreater(sim["meses_economizados"], 0)
        self.assertGreater(sim["juros_economizados"], D("0.00"))
        self.assertEqual(sim["tabela"][-1]["saldo"], D("0.00"))
        self.assertEqual(sim["extra_total"], D("2000.00"))
        self.assertEqual(
            sim["total_pago"],
            total_pago(sim["tabela"]) + D("2000.00"),
        )

    def test_sac_tambem_encurta(self):
        sim = simular_antecipacao(10000, "0.01", 12, 2000, 6, "sac")
        self.assertLess(sim["parcelas_novo"], 12)
        self.assertGreater(sim["juros_economizados"], D("0.00"))
        self.assertEqual(sim["tabela"][-1]["saldo"], D("0.00"))

    def test_extra_maior_que_saldo_quita_na_hora(self):
        sim = simular_antecipacao(10000, "0.01", 12, 999999, 6, "price")
        self.assertEqual(sim["parcelas_novo"], 6)
        self.assertEqual(sim["tabela"][-1]["saldo"], D("0.00"))

    def test_extra_na_primeira_parcela(self):
        sim = simular_antecipacao(10000, "0.01", 12, 1000, 1, "price")
        self.assertLess(sim["parcelas_novo"], 12)
        self.assertEqual(sim["tabela"][0]["extra"], D("1000.00"))

    def test_entradas_invalidas(self):
        for args in [(10000, "0.01", 12, 0, 6, "price"),
                     (10000, "0.01", 12, -5, 6, "price"),
                     (10000, "0.01", 12, 1000, 0, "price"),
                     (10000, "0.01", 12, 1000, 13, "price")]:
            with self.assertRaises(ValueError, msg=str(args)):
                simular_antecipacao(*args)
        with self.assertRaises(ValueError):
            simular_antecipacao(10000, "0.01", 12, 1000, 6, "sac2")


if __name__ == "__main__":
    unittest.main()
