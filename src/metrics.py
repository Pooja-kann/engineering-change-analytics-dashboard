"""Single definitions of KPI logic used by the runnable dashboard and tests."""
from __future__ import annotations
from datetime import date
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def connection(db_path: Path = ROOT / 'data/engineering_changes.sqlite'):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript((ROOT / 'sql/analytics.sql').read_text(encoding='utf-8'))
    return conn


def filters_sql(plants=None, priorities=None, categories=None, alias='c'):
    clauses, params = [], []
    for field, selection in [('plant', plants), ('priority', priorities), ('category', categories)]:
        if selection:
            clauses.append(f'{alias}.{field} IN ({",".join("?" for _ in selection)})')
            params += list(selection)
    return (' AND '.join(clauses) if clauses else '1=1'), params


def summary(conn, as_of: date, plants=None, priorities=None, categories=None):
    where, params = filters_sql(plants, priorities, categories)
    cutoff = as_of.isoformat() + 'T23:59:59'
    # Historical snapshot semantics: only changes submitted on/before selected as-of,
    # with stage events considered only if they occurred by that date.
    where += ' AND c.submitted_at <= ?'
    params.append(cutoff)
    row = conn.execute(f'''SELECT COUNT(*) total_changes,
        SUM(CASE WHEN c.closed_at IS NOT NULL AND c.closed_at <= ? THEN 1 ELSE 0 END) closed_changes,
        SUM(CASE WHEN c.approved_at IS NOT NULL AND c.approved_at <= ? THEN 1 ELSE 0 END) approved_changes,
        ROUND(AVG(CASE WHEN c.approved_at <= ? THEN c.approval_cycle_days END),1) avg_approval_days
        FROM v_changes c WHERE {where}''', [cutoff, cutoff, cutoff] + params).fetchone()
    filtered = f'SELECT change_id FROM changes c WHERE {where}'
    ac = conn.execute(f'''SELECT
        SUM(CASE WHEN a.opened_at <= ? AND (a.completed_at IS NULL OR a.completed_at > ?) THEN 1 ELSE 0 END) open_actions,
        SUM(CASE WHEN a.opened_at <= ? AND (a.completed_at IS NULL OR a.completed_at > ?)
                 AND a.due_at < ? THEN 1 ELSE 0 END) overdue_actions
        FROM actions a WHERE a.change_id IN ({filtered})''',
        [cutoff, cutoff, cutoff, cutoff, as_of.isoformat()+'T00:00:00'] + params).fetchone()
    total = row['total_changes'] or 0
    return {'total_changes': total, 'closed_changes': row['closed_changes'] or 0,
            'approved_changes': row['approved_changes'] or 0,
            'closure_rate': (row['closed_changes'] or 0)/total if total else 0,
            'avg_approval_days': row['avg_approval_days'],
            'open_actions': ac['open_actions'] or 0, 'overdue_actions': ac['overdue_actions'] or 0}


def table(conn, query, params=()):
    import pandas as pd
    return pd.read_sql_query(query, conn, params=params)
