import json
import shutil
import tempfile
import unittest
from pathlib import Path

from validar import DADOS, ROOT, carregar, indicadores, por_mes, por_obra, resumo, situacao


class TestIndicadores(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.medicoes = carregar()

    def test_totais_do_ultimo_mes(self):
        k = indicadores(self.medicoes)
        self.assertEqual(k['mes'], '2026-11-01')
        self.assertEqual((k['total_obras'], k['total_etapas']), (3, 12))
        self.assertEqual(k['orcamento_previsto'], 850000)
        self.assertEqual(k['custo_realizado'], 686000)
        self.assertEqual(k['saldo_orcamentario'], 164000)

    def test_progresso_ponderado_pelo_orcamento(self):
        k = indicadores(self.medicoes)
        self.assertEqual(k['progresso_real_pct'], 71.94)
        self.assertEqual(k['progresso_previsto_pct'], 79.91)
        self.assertEqual(k['desvio_progresso_pp'], -7.97)
        self.assertEqual(k['etapas_em_atraso'], 6)
        self.assertEqual(k['etapas_acima_orcamento'], 2)

    def test_indices_e_custo_final(self):
        k = indicadores(self.medicoes)
        self.assertEqual(k['valor_agregado'], 611500)
        self.assertEqual((k['idc'], k['idp']), (0.891, 0.9))
        self.assertEqual(k['custo_final_estimado'], 953556.83)

    def test_filtro_por_obra(self):
        k = por_obra(self.medicoes)['Edifício Aurora']
        self.assertEqual((k['total_obras'], k['orcamento_previsto'], k['custo_realizado']), (1, 420000, 330000))

    def test_historico_nunca_diminui(self):
        custos = [k['custo_realizado'] for k in por_mes(self.medicoes)]
        self.assertEqual(len(custos), 6)
        self.assertEqual(custos, sorted(custos))

    def test_situacao(self):
        def s(previsto, real):
            return situacao({'progresso_previsto': previsto, 'progresso_real': real})
        self.assertEqual(s(100, 100), 'Concluída')
        self.assertEqual(s(50, 40), 'Em atraso')
        self.assertEqual(s(50, 41), 'Em andamento')
        self.assertEqual(s(0, 0), 'Não iniciada')
        self.assertEqual(s(10, 0), 'Em atraso')

    def test_arquivo_de_conferencia_atualizado(self):
        esperado = json.loads((ROOT / 'docs' / 'indicadores-esperados.json').read_text(encoding='utf-8'))
        self.assertEqual(esperado, resumo(self.medicoes))


class TestDadosRuins(unittest.TestCase):
    def recusa(self, mudar, mensagem):
        with tempfile.TemporaryDirectory() as pasta:
            shutil.copytree(DADOS, pasta, dirs_exist_ok=True)
            arquivo = Path(pasta) / 'medicoes.csv'
            linhas = arquivo.read_text(encoding='utf-8').splitlines()
            mudar(linhas)
            arquivo.write_text('\n'.join(linhas) + '\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, mensagem):
                carregar(pasta)

    def test_medicao_duplicada(self):
        self.recusa(lambda l: l.append(l[-1]), 'duplicada')

    def test_progresso_acima_de_100(self):
        self.recusa(lambda l: l.__setitem__(-1, l[-1].rsplit(',', 1)[0] + ',101'), 'Progresso')

    def test_progresso_que_anda_para_tras(self):
        self.recusa(lambda l: l.__setitem__(-1, l[-1].rsplit(',', 1)[0] + ',1'), 'diminuiu')

    def test_obra_sem_cadastro(self):
        self.recusa(lambda l: l.__setitem__(-1, l[-1].replace('OB03', 'OB99')), 'Obra sem cadastro')


if __name__ == '__main__':
    unittest.main()
