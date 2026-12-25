"""Confere os arquivos do painel sem abrir o Power BI: nomes de campos, posições e páginas.

Não executa DAX nem M. Serve para pegar campo renomeado, visual fora da página ou sobreposto.
"""
import json
import re
import unittest
from pathlib import Path

PAINEL = Path(__file__).resolve().parents[1] / 'painel'
MODELO = PAINEL / 'Obras.SemanticModel' / 'definition'
RELATORIO = PAINEL / 'Obras.Report' / 'definition'


def ler_modelo():
    """Devolve {tabela: {'Column': nomes, 'Measure': nomes}} a partir dos arquivos TMDL."""
    modelo = {}
    for arquivo in (MODELO / 'tables').glob('*.tmdl'):
        texto = arquivo.read_text(encoding='utf-8')
        nomes = {'Column': set(), 'Measure': set()}
        for tipo, com_aspas, simples in re.findall(r"^\t(column|measure) (?:'([^']+)'|([^\s=]+))", texto, re.M):
            nomes[tipo.capitalize()].add(com_aspas or simples)
        modelo[arquivo.stem] = nomes
    return modelo


def campos(no):
    """Percorre o JSON e devolve cada (tipo, tabela, campo) usado."""
    if isinstance(no, dict):
        for tipo in ('Column', 'Measure'):
            if tipo in no and 'Property' in no[tipo]:
                yield tipo, no[tipo]['Expression']['SourceRef']['Entity'], no[tipo]['Property']
        for valor in no.values():
            yield from campos(valor)
    elif isinstance(no, list):
        for valor in no:
            yield from campos(valor)


def json_de(caminho):
    return json.loads(caminho.read_text(encoding='utf-8'))


class TestPainel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modelo = ler_modelo()
        cls.paginas = {p.parent.name: json_de(p) for p in (RELATORIO / 'pages').glob('*/page.json')}
        cls.visuais = {p: [json_de(v) for v in (RELATORIO / 'pages' / p / 'visuals').glob('*/visual.json')] for p in cls.paginas}

    def test_paginas_na_ordem_existem(self):
        self.assertEqual(set(json_de(RELATORIO / 'pages' / 'pages.json')['pageOrder']), set(self.paginas))

    def test_campos_dos_visuais_existem_no_modelo(self):
        usados = [c for visuais in self.visuais.values() for v in visuais for c in campos(v)]
        self.assertGreater(len(usados), 30)
        for tipo, tabela, nome in usados:
            self.assertIn(nome, self.modelo[tabela][tipo], f'{tabela}.{nome}')

    def test_ordenacao_usa_campo_que_esta_no_visual(self):
        # O Power BI ignora a ordenação por um campo que não aparece no visual.
        for visuais in self.visuais.values():
            for v in visuais:
                consulta = v['visual'].get('query', {})
                presentes = {c for papel in consulta.get('queryState', {}).values() for c in campos(papel)}
                for ordem in consulta.get('sortDefinition', {}).get('sort', []):
                    self.assertLessEqual(set(campos(ordem)), presentes, v['name'])

    def test_medidas_citam_campos_que_existem(self):
        medidas = {m for t in self.modelo.values() for m in t['Measure']}
        texto = (MODELO / 'tables' / 'Medicoes.tmdl').read_text(encoding='utf-8').split('\n\tcolumn ')[0]
        for tabela, campo in re.findall(r'(\w*)\[([^\]]+)\]', texto):
            if tabela:
                self.assertIn(campo, self.modelo[tabela]['Column'], f'{tabela}[{campo}]')
            else:
                self.assertIn(campo, medidas, f'[{campo}]')

    def test_visuais_cabem_e_nao_se_sobrepoem(self):
        for pagina, visuais in self.visuais.items():
            caixas = [(v['name'], v['position']) for v in visuais]
            for i, (nome, a) in enumerate(caixas):
                self.assertLessEqual(a['x'] + a['width'], self.paginas[pagina]['width'], nome)
                self.assertLessEqual(a['y'] + a['height'], self.paginas[pagina]['height'], nome)
                for outro, b in caixas[i + 1:]:
                    separados = (a['x'] + a['width'] <= b['x'] or b['x'] + b['width'] <= a['x']
                                 or a['y'] + a['height'] <= b['y'] or b['y'] + b['height'] <= a['y'])
                    self.assertTrue(separados, f'{pagina}: {nome} e {outro}')


if __name__ == '__main__':
    unittest.main()
