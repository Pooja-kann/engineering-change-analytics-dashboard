let
    Source = Csv.Document(File.Contents("C:\REPLACE_WITH_PROJECT_PATH\data\approvals.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted,{{"approval_id",type text},{"change_id",type text},{"stage_number",Int64.Type},{"department",type text},{"reviewer_id",type text},{"assigned_at",type datetime},{"due_at",type datetime},{"decided_at",type datetime},{"decision",type text},{"notes",type text}})
in
    Typed
