"""Testes de exportação: CSV, JSON e relatório HTML."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from simulador.cet import cet
from simulador.credito import comparar, tabela_price, tabela_sac
from simulador.relatorio import exportar_csv, exportar_json, gerar_html


class TestRelatorio(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_csv_tem_cabecalho_e_12_linhas(self):
        caminho = exportar_csv(tabela_price(10000, "0.01", 12), self.dir / "cron.csv")
        with caminho.open(encoding="utf-8") as arquivo:
            linhas = list(csv.reader(arquivo))
        self.assertEqual(linhas[0], ["parcela", "valor", "juros", "amortizacao", "saldo"])
        self.assertEqual(len(linhas), 13)
        self.assertEqual(linhas[1][0], "1")
        self.assertEqual(linhas[-1][-1], "0.00")

    def test_json_preserva_resumo(self):
        caminho = exportar_json(comparar(10000, "0.01", 12), self.dir / "resumo.json")
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        self.assertEqual(dados["price"]["primeira_parcela"], "888.49")
        self.assertEqual(dados["parcelas"], 12)

    def test_html_traz_grafico_tabelas_e_cet(self):
        resultado = comparar(10000, "0.01", 12)
        caminho = gerar_html(
            resultado,
            tabela_price(10000, "0.01", 12),
            tabela_sac(10000, "0.01", 12),
            cet(10000, "0.01", 12),
            self.dir / "relatorio.html",
        )
        texto = caminho.read_text(encoding="utf-8")
        self.assertIn("<svg", texto)
        self.assertIn("Price", texto)
        self.assertIn("SAC", texto)
        self.assertIn("CET mensal", texto)
        self.assertIn("888,49", texto)


if __name__ == "__main__":
    unittest.main()
