"""Refaz em Python as contas do painel, para conferir se o Power BI mostra os mesmos números.

Usa só a biblioteca padrão. Execute na raiz do projeto: python scripts/validar.py
"""
import csv
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DADOS = ROOT / 'data'
LIMITE_DE_ATRASO = 10  # pontos percentuais abaixo do previsto


def ler(nome, pasta=DADOS):
    with (Path(pasta) / nome).open(encoding='utf-8', newline='') as arquivo:
        return [{k: v.strip() for k, v in linha.items()} for linha in csv.DictReader(arquivo)]


def carregar(pasta=DADOS):
    """Lê as medições e recusa dado repetido, fora da faixa ou que ande para trás."""
    obras = {o['obra_id']: o['obra'] for o in ler('obras.csv', pasta)}
    etapas = {e['etapa'] for e in ler('etapas.csv', pasta)}
    medicoes, chaves, anterior = [], set(), {}
    for linha in sorted(ler('medicoes.csv', pasta), key=lambda x: x['mes']):
        m = {
            'mes': date.fromisoformat(linha['mes']),
            'obra_id': linha['obra_id'],
            'etapa': linha['etapa'],
            **{c: Decimal(linha[c]) for c in ('orcamento_previsto', 'custo_acumulado', 'progresso_previsto', 'progresso_real')},
        }
        chave = (m['mes'], m['obra_id'], m['etapa'])
        if chave in chaves:
            raise ValueError(f'Medição duplicada: {chave}')
        chaves.add(chave)
        if m['mes'].day != 1:
            raise ValueError(f'O mês deve ser o dia 1: {chave}')
        if m['obra_id'] not in obras:
            raise ValueError(f'Obra sem cadastro: {chave}')
        if m['etapa'] not in etapas:
            raise ValueError(f'Etapa sem cadastro: {chave}')
        if m['orcamento_previsto'] <= 0 or m['custo_acumulado'] < 0:
            raise ValueError(f'Valor financeiro inválido: {chave}')
        for campo in ('progresso_previsto', 'progresso_real'):
            if not 0 <= m[campo] <= 100:
                raise ValueError(f'Progresso inválido: {chave}')
        antes = anterior.get(chave[1:])
        if antes:
            for campo in ('custo_acumulado', 'progresso_previsto', 'progresso_real'):
                if m[campo] < antes[campo]:
                    raise ValueError(f'Valor acumulado diminuiu em {campo}: {chave}')
        anterior[chave[1:]] = m
        m['obra'] = obras[m['obra_id']]
        medicoes.append(m)
    return medicoes


def situacao(m):
    if m['progresso_real'] >= 100:
        return 'Concluída'
    if m['progresso_previsto'] - m['progresso_real'] >= LIMITE_DE_ATRASO:
        return 'Em atraso'
    return 'Não iniciada' if m['progresso_real'] == 0 else 'Em andamento'


def indicadores(medicoes):
    """Indicadores do último mês presente nas medições recebidas, como faz o painel."""
    if not medicoes:
        raise ValueError('Nenhuma medição para analisar')
    mes = max(m['mes'] for m in medicoes)
    atual = [m for m in medicoes if m['mes'] == mes]

    orcamento = sum(m['orcamento_previsto'] for m in atual)
    custo = sum(m['custo_acumulado'] for m in atual)
    planejado = sum(m['orcamento_previsto'] * m['progresso_previsto'] for m in atual) / 100
    agregado = sum(m['orcamento_previsto'] * m['progresso_real'] for m in atual) / 100
    idc = agregado / custo if custo else None
    idp = agregado / planejado if planejado else None
    estimado = orcamento / idc if idc else None

    def n(valor, casas=2):
        return None if valor is None else float(round(valor, casas))

    return {
        'mes': mes.isoformat(),
        'total_obras': len({m['obra_id'] for m in atual}),
        'total_etapas': len(atual),
        'orcamento_previsto': n(orcamento),
        'custo_realizado': n(custo),
        'saldo_orcamentario': n(orcamento - custo),
        'orcamento_utilizado_pct': n(custo / orcamento * 100),
        'progresso_real_pct': n(agregado / orcamento * 100),
        'progresso_previsto_pct': n(planejado / orcamento * 100),
        'desvio_progresso_pp': n((agregado - planejado) / orcamento * 100),
        'valor_agregado': n(agregado),
        'idc': n(idc, 3),
        'idp': n(idp, 3),
        'custo_final_estimado': n(estimado),
        'desvio_final_estimado': n(estimado - orcamento) if estimado else None,
        'etapas_em_atraso': sum(situacao(m) == 'Em atraso' for m in atual),
        'etapas_acima_orcamento': sum(m['custo_acumulado'] > m['orcamento_previsto'] for m in atual),
    }


def por_mes(medicoes):
    return [indicadores([m for m in medicoes if m['mes'] == mes]) for mes in sorted({m['mes'] for m in medicoes})]


def por_obra(medicoes):
    return {obra: indicadores([m for m in medicoes if m['obra'] == obra]) for obra in dict.fromkeys(m['obra'] for m in medicoes)}


def resumo(medicoes):
    return {'geral': indicadores(medicoes), 'por_obra': por_obra(medicoes), 'por_mes': por_mes(medicoes)}


if __name__ == '__main__':
    print(json.dumps(resumo(carregar()), ensure_ascii=False, indent=2))
