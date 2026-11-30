let
    // Substitua pelo caminho completo do CSV no seu computador.
    Caminho = "C:\dados\obras.csv",
    Fonte = Csv.Document(File.Contents(Caminho), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Cabecalhos, {
        {"obra_id", type text}, {"obra", type text}, {"etapa", type text},
        {"orcamento_previsto", Currency.Type}, {"custo_realizado", Currency.Type},
        {"progresso_previsto", type number}, {"progresso_real", type number}
    }, "en-US"),
    TextoLimpo = Table.TransformColumns(Tipos, {
        {"obra_id", each Text.Upper(Text.Trim(_)), type text},
        {"obra", each Text.Trim(_), type text}, {"etapa", each Text.Trim(_), type text}
    }),
    Invalidas = Table.SelectRows(TextoLimpo, each
        [obra_id] = null or [obra_id] = "" or [obra] = null or [obra] = "" or [etapa] = null or [etapa] = "" or
        [orcamento_previsto] = null or [custo_realizado] = null or [progresso_previsto] = null or [progresso_real] = null or
        [orcamento_previsto] <= 0 or [custo_realizado] < 0 or
        [progresso_previsto] < 0 or [progresso_previsto] > 100 or [progresso_real] < 0 or [progresso_real] > 100),
    Validadas = if Table.RowCount(Invalidas) > 0 then error "Existem registros invalidos no CSV. Revise os dados." else TextoLimpo,
    Chaves = Table.Group(Validadas, {"obra_id", "etapa"}, {{"quantidade", each Table.RowCount(_), Int64.Type}}),
    Unicas = if Table.RowCount(Table.SelectRows(Chaves, each [quantidade] > 1)) > 0 then error "Existem etapas duplicadas por obra." else Validadas,
    Percentuais = Table.TransformColumns(Unicas, {
        {"progresso_previsto", each _ / 100, Percentage.Type},
        {"progresso_real", each _ / 100, Percentage.Type}
    }),
    Status = Table.AddColumn(Percentuais, "status_etapa", each
        if [progresso_real] >= 1 then "Concluida"
        else if Number.Round([progresso_previsto] - [progresso_real], 6) >= 0.10 then "Em atraso"
        else "Em andamento", type text)
in
    Status
