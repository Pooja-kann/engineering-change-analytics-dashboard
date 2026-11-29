let
    Source = Csv.Document(File.Contents("C:\REPLACE_WITH_PROJECT_PATH\data\changes.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted,{{"change_id",type text},{"title",type text},{"category",type text},{"priority",type text},{"plant",type text},{"lead_department",type text},{"created_at",type datetime},{"submitted_at",type datetime},{"approved_at",type datetime},{"closed_at",type datetime},{"status",type text},{"required_approvals",Int64.Type},{"data_classification",type text}})
in
    Typed
