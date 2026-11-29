let
    Source = Csv.Document(File.Contents("C:\REPLACE_WITH_PROJECT_PATH\data\actions.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted,{{"action_id",type text},{"change_id",type text},{"department",type text},{"owner_id",type text},{"description",type text},{"opened_at",type datetime},{"due_at",type datetime},{"completed_at",type datetime},{"status",type text}})
in
    Typed
