# Controle de Obras

Painel de Power BI que responde três perguntas sobre obras de construção: **o dinheiro vai dar? A obra está no prazo? Quando o problema começou?**

![Prévia da visão geral](docs/previa-visao-geral.png)

> **Prévia.** A imagem foi desenhada a partir das posições do relatório e dos números calculados em Python. Não é uma captura do Power BI. Os dados são **fictícios** e não representam uma empresa real.

## O que o painel mostra

Nos dados de exemplo, três obras somam R$ 850 mil de orçamento. À primeira vista ainda sobram R$ 164 mil. Mas só 71,9% da obra está pronta, contra 79,9% previstos, e cada R$ 1,00 gasto virou R$ 0,89 de obra. **Se o ritmo continuar, o custo final fica cerca de R$ 104 mil acima do orçamento.**

| Página | Para que serve |
| --- | --- |
| Visão geral | Orçamento, custo, custo final estimado e avanço de cada obra |
| Evolução | Avanço, gasto e índices mês a mês |
| Etapas | Situação de cada etapa, com as atrasadas em destaque |

![Prévia da evolução mensal](docs/previa-evolucao.png)

## Abrir no Power BI

Você precisa do [Power BI Desktop](https://powerbi.microsoft.com/pt-br/desktop/) atualizado, que é gratuito e só roda no Windows.

1. Baixe o repositório em **Code > Download ZIP** e extraia.
2. Abra `painel/Obras.pbip`.
3. Clique em **Atualizar**. Se ele perguntar como acessar os dados, escolha **Anônimo** e **Conectar**.

Os dados vêm dos arquivos CSV deste repositório, então não é preciso ajustar caminho. Para usar outros dados, mude o parâmetro `PastaDados` em **Transformar dados > Editar parâmetros**.

## Como os dados estão organizados

```text
Obras ──┐
Etapas ─┼─▶ Medicoes (uma linha por mês, obra e etapa)
Calendario ─┘
```

| Arquivo | Conteúdo |
| --- | --- |
| `data/medicoes.csv` | Orçamento, custo acumulado e progresso de cada etapa, de junho a novembro de 2026 |
| `data/obras.csv` | Cadastro das obras |
| `data/etapas.csv` | Etapas, na ordem em que acontecem |

O calendário é montado no Power Query, com os meses que têm medição.

## Regras de negócio

- **Custo e progresso são acumulados.** Por isso o painel usa sempre o último mês selecionado, sem somar meses.
- **O avanço é ponderado pelo orçamento.** Uma etapa cara pesa mais. É uma aproximação, não uma medição de engenharia.
- **Em atraso:** progresso real 10 pontos ou mais abaixo do previsto.
- **Índice de custo (IDC):** valor da obra pronta ÷ custo. Abaixo de 1, gasta mais do que avança.
- **Índice de prazo (IDP):** valor da obra pronta ÷ valor previsto. Abaixo de 1, está atrasada.
- **Custo final estimado:** orçamento ÷ IDC. É uma estimativa que supõe o mesmo ritmo de gasto, não uma previsão. O total geral usa o IDC geral, então não é a soma das obras.
- **Saldo não é economia:** é o orçamento que ainda não foi gasto, com obra por fazer.

As contas de IDC, IDP e custo final vêm da análise de valor agregado, usada em gestão de projetos.

## Testes

```bash
python scripts/validar.py
python -m unittest discover -s scripts -v
```

Só precisa do Python, sem instalar nada. Os testes rodam a cada pull request:

- **Contas:** refaz os indicadores em Python. O resultado fica em `docs/indicadores-esperados.json`, para comparar com o painel.
- **Dados:** recusa medição repetida, obra sem cadastro, progresso acima de 100% ou acumulado que diminui.
- **Painel:** confere se os campos usados existem no modelo e se nenhum visual se sobrepõe ou sai da página.

Os testes não executam DAX nem Power Query. Essa parte se confere no Power BI, comparando com a tabela:

| Indicador, sem filtro | Resultado |
| --- | ---: |
| Orçamento previsto | R$ 850.000 |
| Custo até agora | R$ 686.000 |
| Custo final estimado | R$ 953.557 |
| Avanço real | 71,9% |
| Etapas em atraso | 6 de 12 |
| IDC e IDP em novembro | 0,89 e 0,90 |

## Tecnologias

Power BI (formato PBIP, com modelo em TMDL e relatório em PBIR), DAX, Power Query, Python e GitHub Actions.

```text
painel/     projeto do Power BI: modelo, medidas e páginas
data/       dados fictícios em CSV
scripts/    conferência das contas e testes
docs/       prévias e resultados esperados
```
