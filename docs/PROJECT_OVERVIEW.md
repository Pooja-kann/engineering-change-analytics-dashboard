# Portfolio walkthrough (interview talking points)

**Business question:** Where are engineering change requests slowing down, and how much implementation work is overdue?

**Data model:** Each change has 0–4 ordered departmental review assignments and 1–4 follow-up actions. The model uses 3 relational tables with change IDs as primary/foreign keys. Records are synthetic and seeded to be reproducible.

**Metrics:** Approval cycle duration is measured from submission to the final approval. Reviewing-department turnaround is assigned-to-approved, intentionally distinct from overall change approval cycle. An overdue action is unresolved at the reporting snapshot and has a due date before that day.

**Sample limitation:** Department averages are descriptive, not causal. Synthetic review delays intentionally vary by department so a bottleneck can be demonstrated; rankings are fictional and cannot be used to make real Mitsubishi/industry performance claims.

**Technical decisions:** SQLite keeps setup simple and supports SQL views; Python owns data generation and validation; Streamlit gives a local dashboard; Power BI receives CSVs and DAX. Separate approvals and actions tables avoid dangerous fact-to-fact joins.

**Possible presentation demo:** Start with the five KPIs; apply the Critical priority filter; explain bottleneck chart versus open-actions chart; filter to a single plant; scroll to change register and download filtered CSV; then show SQL views and passing tests.
