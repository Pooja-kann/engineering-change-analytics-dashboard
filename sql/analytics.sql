-- SQLite analytic views. All time differences are calendar days unless labeled otherwise.
-- Current backlog/overdue are evaluated against the selected as-of date in Python/DAX.
DROP VIEW IF EXISTS v_changes;
CREATE VIEW v_changes AS
SELECT c.*,
  ROUND((julianday(c.approved_at)-julianday(c.submitted_at)),2) AS approval_cycle_days,
  ROUND((julianday(c.closed_at)-julianday(c.submitted_at)),2) AS end_to_end_days,
  strftime('%Y-%m',c.submitted_at) AS submitted_month,
  CASE WHEN c.closed_at IS NOT NULL THEN 1 ELSE 0 END AS is_closed,
  CASE WHEN c.approved_at IS NOT NULL THEN 1 ELSE 0 END AS is_approved
FROM changes c;

DROP VIEW IF EXISTS v_approvals;
CREATE VIEW v_approvals AS
SELECT a.*, c.plant,c.priority,c.category,c.lead_department,
  ROUND((julianday(a.decided_at)-julianday(a.assigned_at)),2) AS review_days,
  CASE WHEN a.decision='Approved' THEN 1 ELSE 0 END AS approved_flag,
  CASE WHEN a.decision='Pending' THEN 1 ELSE 0 END AS pending_flag,
  CASE WHEN a.decided_at IS NOT NULL AND a.decided_at > a.due_at THEN 1 ELSE 0 END AS late_decision_flag
FROM approvals a JOIN changes c ON c.change_id=a.change_id;

DROP VIEW IF EXISTS v_actions;
CREATE VIEW v_actions AS
SELECT a.*,c.plant,c.priority,c.category,c.lead_department,
  ROUND(julianday(a.completed_at)-julianday(a.opened_at),2) AS action_completion_days,
  CASE WHEN a.status='Completed' AND a.completed_at > a.due_at THEN 1 ELSE 0 END AS completed_late_flag
FROM actions a JOIN changes c ON c.change_id=a.change_id;

DROP VIEW IF EXISTS v_department_performance;
CREATE VIEW v_department_performance AS
SELECT d.department,
  COUNT(*) AS total_reviews,
  SUM(CASE WHEN d.decision='Pending' THEN 1 ELSE 0 END) AS pending_reviews,
  ROUND(AVG(CASE WHEN d.decision='Approved' THEN d.review_days END),2) AS avg_approved_review_days,
  SUM(CASE WHEN d.decision='Approved' AND d.late_decision_flag=1 THEN 1 ELSE 0 END) AS approved_late_reviews
FROM v_approvals d GROUP BY d.department;

DROP VIEW IF EXISTS v_monthly_throughput;
CREATE VIEW v_monthly_throughput AS
SELECT submitted_month,
 COUNT(*) AS submitted_changes,
 SUM(is_approved) AS approved_changes,
 SUM(is_closed) AS closed_changes,
 ROUND(AVG(approval_cycle_days),2) AS avg_approval_cycle_days
FROM v_changes GROUP BY submitted_month;
