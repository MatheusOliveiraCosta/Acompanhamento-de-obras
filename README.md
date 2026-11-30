# Controle de Obras BI

Projeto de portfólio de Business Intelligence para acompanhar o orçamento e o avanço físico de obras de construção civil. Utiliza uma base **inteiramente fictícia**, com três obras e quatro etapas por obra. Não representa dados de uma empresa real.

![Prévia conceitual do painel](docs/preview.svg)

> A imagem é uma prévia conceitual criada a partir dos dados do projeto, não uma captura do Power BI. O relatório nativo deve ser montado seguindo o tutorial abaixo. Os códigos M e DAX estão disponíveis; não foi executado o Power BI Desktop neste ambiente.

## Objetivos

- Identificar etapas com atraso em relação ao progresso planejado.
- Comparar orçamento previsto e custo realizado por obra e etapa.
- Acompanhar o progresso físico ponderado pelo orçamento de cada etapa.
- Demonstrar transformação de dados com Power Query (M) e medidas DAX.

## Tecnologias

| Tecnologia | Aplicação |
| --- | --- |
| Power Query / M | Importação, tipagem, limpeza, validação e classificação das etapas |
| DAX | Medidas financeiras e de progresso sensíveis aos filtros |
| Power BI Desktop | Montagem de gráficos e indicadores |
| Python 3 | Conferência independente dos resultados e testes automatizados |
| GitHub Actions | Execução dos testes em pushes e pull requests |

## Estrutura

```text
controle-obras-bi/
├── data/obras.csv
├── power-query/Obras.m
├── dax/medidas.dax
├── scripts/validar.py
├── scripts/test_validar.py
├── docs/indicadores-esperados.json
├── docs/preview.svg
├── .github/workflows/tests.yml
└── README.md
```

## Como montar no Power BI Desktop (Windows)

1. Baixe ou clone o repositório e extraia os arquivos, se necessário.
2. Abra o Power BI Desktop e crie um relatório em branco.
3. Em **Transformar dados**, escolha **Nova fonte > Consulta nula**. Renomeie a consulta para `Obras` (o nome deve corresponder ao utilizado nas medidas DAX).
4. Abra o **Editor Avançado**, substitua o conteúdo pelo arquivo `power-query/Obras.m` e altere a variável `Caminho` para o caminho absoluto do CSV na sua máquina. Exemplo: `C:\Users\Usuario\Documents\controle-obras-bi\data\obras.csv`. As barras invertidas não precisam ser duplicadas em strings M.
5. Confirme e verifique as 12 linhas. Escolha **Fechar e aplicar**.
6. Em **Modelagem > Nova medida**, cole **uma medida por vez** de `dax/medidas.dax`, na ordem em que aparecem. Se estiver usando separadores DAX localizados, substitua as vírgulas entre argumentos por ponto e vírgula.
7. Formate orçamento, custo e saldo como moeda BRL; as três medidas terminadas em `%` como porcentagem com duas casas; desvio como decimal com duas casas (em pontos percentuais); contagens como inteiros.
8. Crie uma página com os visuais da tabela abaixo. Use os filtros por obra e etapa para verificar a interação entre medidas.
9. Salve como `ControleObras.pbix` ou, para versionar em texto, salve como projeto do Power BI (`.pbip`), caso o formato esteja disponível na sua instalação. Não publique um arquivo com caminhos ou dados pessoais sem revisá-lo.

### Visuais sugeridos

| Visual | Campos |
| --- | --- |
| Segmentação de dados | `Obras[obra]`, `Obras[etapa]` |
| Cartões | Orcamento Previsto, Custo Realizado, Saldo Orcamentario, Progresso Real %, Etapas em Atraso |
| Colunas agrupadas | Eixo: `Obras[obra]`; valores: Orcamento Previsto e Custo Realizado |
| Barras agrupadas | Eixo: `Obras[obra]`; valores: Progresso Previsto % e Progresso Real % |
| Tabela | obra, etapa, status_etapa, Orcamento Previsto, Custo Realizado, Progresso Real %, Desvio Progresso pp |

Use vermelho para desvio de progresso negativo e para etapas em atraso. No cartão de saldo, um valor positivo indica orçamento ainda não consumido, **não economia definitiva**. Não há série temporal: os registros são uma fotografia de um único momento fictício.

## Regras de negócio

- A granularidade da tabela é uma etapa por obra, com chave composta `obra_id + etapa`.
- O CSV utiliza números de 0 a 100 para progresso; a consulta M converte para frações de 0 a 1.
- Uma etapa concluída tem progresso real de 100%. Uma etapa não concluída está em atraso quando o progresso real está pelo menos 10 pontos percentuais abaixo do previsto. O restante está em andamento.
- O progresso agregado é uma média ponderada pelo orçamento de cada etapa. O peso financeiro é uma aproximação demonstrativa do progresso físico, não uma medição de engenharia certificada.
- O desvio de progresso é o progresso real menos o previsto, em pontos percentuais. Um valor negativo indica atraso agregado.
- O saldo é orçamento previsto menos custo realizado. O percentual utilizado é custo dividido pelo orçamento.
- Etapas acima do orçamento são aquelas cujo custo realizado supera seu orçamento total; isso não representa uma previsão de custo final.

## Verificação em Python

Não exige bibliotecas externas. Execute na raiz do projeto:

```bash
python scripts/validar.py
python -m unittest discover -s scripts -v
```

Resultados esperados sem filtros (conferência Python):

| Indicador | Resultado |
| --- | ---: |
| Obras | 3 |
| Orçamento previsto | R$ 850.000,00 |
| Custo realizado | R$ 686.000,00 |
| Saldo orçamentário | R$ 164.000,00 |
| Orçamento utilizado | 80,71% |
| Progresso real | 71,94% |
| Progresso previsto | 79,91% |
| Desvio | -7,97 pp |
| Etapas em atraso | 6 |
| Etapas acima do orçamento | 2 |

No filtro `Edificio Aurora`, o orçamento deve ser R$ 420.000,00 e o custo R$ 330.000,00. Compare esses valores com o relatório Power BI montado. Os testes verificam a implementação Python, não executam M ou DAX.

## Próximos passos

- Montar e validar o relatório no Power BI, adicionar uma captura real do painel e versionar o arquivo de projeto.
- Evoluir a base para snapshots mensais e uma dimensão de calendário, caso seja necessário acompanhar a evolução histórica.

## Referências

- [Power Query M — referência](https://learn.microsoft.com/pt-br/powerquery-m/)
- [DAX — referência](https://learn.microsoft.com/pt-br/dax/)
- [Projetos Power BI Desktop (PBIP)](https://learn.microsoft.com/pt-br/power-bi/developer/projects/projects-overview)
