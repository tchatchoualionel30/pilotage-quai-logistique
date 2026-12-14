let
    Source = Excel.CurrentWorkbook(){[Name="ActionsQuai"]}[Content],
    Types = Table.TransformColumnTypes(Source, {{"Commande", type text}, {"Site", type text},
        {"Quai", type text}, {"Reste", Int64.Type}, {"Retard", Int64.Type}, {"Due", Int64.Type}}),
    Valide = if Table.RowCount(Types) = Table.RowCount(Table.Distinct(Types,{"Commande"}))
             then Types else error "Identifiants de commande en double",
    Dues = Table.SelectRows(Valide, each [Due]=1),
    ParQuai = Table.Group(Dues, {"Site","Quai"}, {
        {"Commandes dues", each Table.RowCount(_), Int64.Type},
        {"Retard de préparation", each List.Sum([Retard]), Int64.Type}}),
    Priorites = Table.Sort(ParQuai,{{"Retard de préparation",Order.Descending},{"Quai",Order.Ascending}})
in Priorites
