"""Validação independente dos indicadores do painel usando somente Python padrão."""
import csv
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def carregar(caminho=ROOT / 'data' / 'obras.csv'):
    registros, chaves = [], set()
    with caminho.open(encoding='utf-8', newline='') as arquivo:
        for linha in csv.DictReader(arquivo):
            for campo in ('obra_id', 'obra', 'etapa'):
                linha[campo] = linha[campo].strip()
                if not linha[campo]:
                    raise ValueError(f'Campo vazio: {campo}')
            linha['obra_id'] = linha['obra_id'].upper()
            chave = (linha['obra_id'], linha['etapa'])
            if chave in chaves:
                raise ValueError(f'Etapa duplicada: {chave}')
            chaves.add(chave)
            for campo in ('orcamento_previsto', 'custo_realizado', 'progresso_previsto', 'progresso_real'):
                linha[campo] = Decimal(linha[campo])
            if not (linha['orcamento_previsto'] > 0 and linha['custo_realizado'] >= 0):
                raise ValueError(f'Valor financeiro inválido: {chave}')
            for campo in ('progresso_previsto', 'progresso_real'):
                if not 0 <= linha[campo] <= 100:
                    raise ValueError(f'Progresso inválido: {chave}')
            registros.append(linha)
    return registros


def indicadores(registros):
    if not registros:
        raise ValueError('Nenhuma etapa para analisar')
    previsto = sum(r['orcamento_previsto'] for r in registros)
    realizado = sum(r['custo_realizado'] for r in registros)
    def ponderado(campo):
        return sum(r['orcamento_previsto'] * r[campo] for r in registros) / previsto
    real = ponderado('progresso_real')
    plano = ponderado('progresso_previsto')
    def arredondar(valor):
        return float(round(valor, 2))
    return {
        'total_obras': len({r['obra_id'] for r in registros}),
        'orcamento_previsto': arredondar(previsto),
        'custo_realizado': arredondar(realizado),
        'saldo_orcamentario': arredondar(previsto - realizado),
        'orcamento_utilizado_pct': arredondar(realizado / previsto * 100),
        'progresso_real_pct': arredondar(real),
        'progresso_previsto_pct': arredondar(plano),
        'desvio_progresso_pp': arredondar(real - plano),
        'etapas_em_atraso': sum(r['progresso_real'] < 100 and r['progresso_previsto'] - r['progresso_real'] >= 10 for r in registros),
        'etapas_acima_orcamento': sum(r['custo_realizado'] > r['orcamento_previsto'] for r in registros),
    }


if __name__ == '__main__':
    print(json.dumps(indicadores(carregar()), ensure_ascii=False, indent=2))
