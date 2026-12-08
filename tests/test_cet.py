"""Testes do CET: IOF, taxa interna e propriedades financeiras.

O CET é validado de duas formas: casos triviais com valor exato
calculável à mão e conferência cruzada da bisseção em Decimal contra
uma implementação independente em float.
"""

import unittest
from decimal import Decimal

from simulador.cet import cet, iof
from simulador.credito import tabela_price, total_pago

D = Decimal


def _cet_mensal_float(valor_liquido: float, parcelas: list[float]) -> float:
    """Taxa interna por bisseção em float — implementação independente."""
    baixo, alto = 0.0, 1.0
    for _ in range(200):
        meio = (baixo + alto) / 2
        vp = sum(v / (1 + meio) ** (i + 1) for i, v in enumerate(parcelas))
        if vp > valor_liquido:
            baixo = meio
        else:
            alto = meio
    return (baixo + alto) / 2


class TestIof(unittest.TestCase):
    def test_iof_parcela_unica_exato(self):
        # 1 parcela, taxa zero: fixo 0,38% + diário 0,0082% x 30 dias.
        # 10000 x (0,0038 + 0,00246) = 62,60.
        tabela = tabela_price(10000, "0", 1)
        self.assertEqual(iof(tabela, 10000), D("62.60"))

    def test_iof_cresce_com_prazo(self):
        curto = iof(tabela_price(10000, "0.01", 6), 10000)
        longo = iof(tabela_price(10000, "0.01", 12), 10000)
        self.assertGreater(curto, D("38.00"))  # acima do fixo de 0,38%
        self.assertGreater(longo, curto)

    def test_iof_parametrizavel(self):
        # Sem alíquota, sem IOF; com outra alíquota fixa, o valor muda.
        tabela = tabela_price(10000, "0", 1)
        self.assertEqual(
            iof(tabela, 10000, aliquota_fixa="0", aliquota_diaria="0"),
            D("0.00"),
        )
        # Fixo 1% (R$ 100,00) + diário 0,0082% x 30 dias (R$ 24,60).
        self.assertEqual(iof(tabela, 10000, aliquota_fixa="0.01"), D("124.60"))

    def test_iof_teto_365_dias(self):
        # 24 meses: o diário para de acumular aos 365 dias.
        tabela = tabela_price(10000, "0.01", 24)
        valor = iof(tabela, 10000)
        teto = D("10000") * (D("0.0038") + D("0.000082") * 365)
        self.assertLessEqual(valor, teto)


class TestCet(unittest.TestCase):
    def test_cet_maior_que_taxa_nominal(self):
        resultado = cet(10000, "0.01", 12)
        self.assertGreater(resultado["cet_mensal"], D("1.00"))
        self.assertGreater(resultado["cet_anual"], D("12.68"))
        self.assertLess(resultado["valor_liquido"], D("10000.00"))
        self.assertEqual(
            resultado["valor_liquido"],
            D("10000.00") - resultado["iof"],
        )

    def test_cet_confere_com_float(self):
        from simulador.cet import _taxa_interna_mensal

        resultado = cet(10000, "0.01", 12)
        tabela = tabela_price(10000, "0.01", 12)
        parcelas = [linha["valor"] for linha in tabela]
        interno = _taxa_interna_mensal(resultado["valor_liquido"], parcelas)
        esperado = _cet_mensal_float(
            float(resultado["valor_liquido"]),
            [float(valor) for valor in parcelas],
        )
        self.assertAlmostEqual(float(interno), esperado, places=5)
        # O CET exibido é a taxa interna arredondada para 2 casas (%).
        self.assertAlmostEqual(
            float(resultado["cet_mensal"]) / 100, esperado, places=2
        )

    def test_cet_com_tarifa_e_seguro(self):
        base = cet(10000, "0.01", 12)
        com_custos = cet(10000, "0.01", 12, tarifa=100, seguro=50)
        self.assertEqual(
            com_custos["valor_liquido"], base["valor_liquido"] - D("150.00")
        )
        self.assertGreater(com_custos["cet_mensal"], base["cet_mensal"])

    def test_cet_sac(self):
        resultado = cet(10000, "0.01", 12, sistema="sac")
        self.assertEqual(resultado["sistema"], "sac")
        self.assertGreater(resultado["cet_mensal"], D("1.00"))

    def test_cet_taxa_zero(self):
        # Sem juros, o CET é só o efeito do IOF sobre o valor líquido.
        resultado = cet(10000, "0", 12)
        self.assertGreater(resultado["cet_mensal"], D("0.00"))
        self.assertEqual(resultado["total_pago"], total_pago(tabela_price(10000, "0", 12)))

    def test_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            cet(10000, "0.01", 12, tarifa=-1)
        with self.assertRaises(ValueError):
            cet(100, "0.01", 12, tarifa=1000)  # custos consomem o crédito


if __name__ == "__main__":
    unittest.main()
