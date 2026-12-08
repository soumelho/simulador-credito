"""Testes da CLI: saídas, flags e arquivos exportados."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path

from simulador.__main__ import main
from simulador.relatorio import formatar_brl, formatar_numero


class TestFormatacao(unittest.TestCase):
    def test_brl(self):
        self.assertEqual(formatar_brl(Decimal(10000)), "R$ 10.000,00")
        self.assertEqual(formatar_brl(Decimal("888.49")), "R$ 888,49")
        self.assertEqual(formatar_brl(Decimal("0.5")), "R$ 0,50")

    def test_numero(self):
        self.assertEqual(formatar_numero(Decimal("12.68")), "12,68")
        self.assertEqual(formatar_numero(Decimal(1)), "1,00")


def rodar(argv: list[str]) -> str:
    saida = io.StringIO()
    with redirect_stdout(saida):
        codigo = main(argv)
    assert codigo == 0
    return saida.getvalue()


class TestCli(unittest.TestCase):
    def test_basico(self):
        texto = rodar(["10000", "0.01", "12"])
        self.assertIn("Valor: R$ 10.000,00", texto)
        self.assertIn("PRICE: 1ª parcela R$ 888,49", texto)
        self.assertIn("SAC: 1ª parcela R$ 933,33", texto)
        self.assertIn("efetiva anual: 12,68%", texto)

    def test_cet(self):
        texto = rodar(["10000", "0.01", "12", "--cet"])
        self.assertIn("CET: IOF R$ 200,82", texto)
        self.assertIn("1,32% a.m. / 17,08% a.a.", texto)

    def test_cet_com_tarifa(self):
        texto = rodar(["10000", "0.01", "12", "--cet", "--tarifa", "50"])
        self.assertIn("líquido R$ 9.749,18", texto)

    def test_antecipacao(self):
        texto = rodar(["10000", "0.01", "12", "--extra", "2000", "--mes-extra", "6"])
        self.assertIn("10x em vez de 12x", texto)
        self.assertIn("juros economizados R$ 107,52", texto)

    def test_extra_sem_mes_erro(self):
        with self.assertRaises(SystemExit):
            main(["10000", "0.01", "12", "--extra", "2000"])

    def test_exportacoes(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            texto = rodar([
                "10000", "0.01", "12",
                "--csv", str(base / "cron.csv"),
                "--json", str(base / "resumo.json"),
                "--html", str(base / "relatorio.html"),
            ])
            self.assertIn("CSV:", texto)
            self.assertIn("JSON:", texto)
            self.assertIn("HTML:", texto)
            self.assertTrue((base / "cron.csv").exists())
            self.assertTrue((base / "relatorio.html").exists())
            dados = json.loads((base / "resumo.json").read_text(encoding="utf-8"))
            self.assertEqual(dados["price"]["primeira_parcela"], "888.49")

    def test_uso_invalido(self):
        with self.assertRaises(SystemExit):
            main([])


if __name__ == "__main__":
    unittest.main()
