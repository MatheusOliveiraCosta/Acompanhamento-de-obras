import unittest
import tempfile
from pathlib import Path
from validar import carregar, indicadores, ROOT


class TestIndicadores(unittest.TestCase):
    def test_totais(self):
        k = indicadores(carregar())
        self.assertEqual(k['orcamento_previsto'], 850000)
        self.assertEqual(k['custo_realizado'], 686000)
        self.assertEqual(k['saldo_orcamentario'], 164000)
        self.assertEqual(k['total_obras'], 3)

    def test_progresso_ponderado(self):
        k = indicadores(carregar())
        self.assertEqual(k['progresso_real_pct'], 71.94)
        self.assertEqual(k['progresso_previsto_pct'], 79.91)
        self.assertEqual(k['desvio_progresso_pp'], -7.97)
        self.assertEqual(k['etapas_em_atraso'], 6)
        self.assertEqual(k['etapas_acima_orcamento'], 2)

    def test_filtro_obra(self):
        k = indicadores([r for r in carregar() if r['obra_id'] == 'OB01'])
        self.assertEqual(k['total_obras'], 1)
        self.assertEqual(k['orcamento_previsto'], 420000)
        self.assertEqual(k['custo_realizado'], 330000)

    def test_duplicidade(self):
        linhas = (ROOT / 'data' / 'obras.csv').read_text().splitlines()
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / 'duplicado.csv'
            arquivo.write_text('\n'.join(linhas + [linhas[1]]) + '\n')
            with self.assertRaisesRegex(ValueError, 'duplicada'):
                carregar(arquivo)

    def test_progresso_invalido(self):
        linhas = (ROOT / 'data' / 'obras.csv').read_text().splitlines()
        linhas[1] = linhas[1].rsplit(',', 1)[0] + ',101'
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / 'invalido.csv'
            arquivo.write_text('\n'.join(linhas) + '\n')
            with self.assertRaisesRegex(ValueError, 'Progresso'):
                carregar(arquivo)


if __name__ == '__main__':
    unittest.main()
