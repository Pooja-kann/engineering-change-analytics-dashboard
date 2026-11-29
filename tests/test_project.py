from datetime import date
from pathlib import Path
import sqlite3
import sys
import tempfile
from contextlib import closing
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from generate_data import make_dataset, write_data
from metrics import connection, summary


def test_deterministic():
    assert make_dataset(40, 71) == make_dataset(40, 71)


def test_different_seeds_change_data():
    assert make_dataset(40, 71) != make_dataset(40, 72)


def test_row_counts_and_foreign_keys():
    with tempfile.TemporaryDirectory() as tmp:
        counts=write_data(Path(tmp),60,2026,date(2026,11,29))
        assert counts['changes']==60
        with closing(sqlite3.connect(Path(tmp)/'engineering_changes.sqlite')) as c:
            assert c.execute('PRAGMA foreign_key_check').fetchall()==[]
            assert c.execute('SELECT COUNT(*) FROM approvals').fetchone()[0] > 60


def test_valid_workflow_status():
    changes, approvals, actions=make_dataset(70)
    assert all(c[10] in {'Closed','Approved','Rejected','In Review','Submitted'} for c in changes)
    assert all(c[9] is not None for c in changes)
    assert all(a[8] in {'Approved','Rejected','Pending'} for a in approvals)
    assert all(a[8]=='Pending' or a[7] for a in approvals)
    assert all(a[8]!='Pending' or a[7]=='' for a in approvals)
    assert all(a[8]=='Completed' or a[7]=='' for a in actions)


def test_closed_changes_have_approved_date_and_all_actions_completed():
    changes,_,actions=make_dataset(100)
    closed={c[0] for c in changes if c[10]=='Closed'}
    assert all(c[8] and c[9] for c in changes if c[0] in closed)
    assert all(a[8]=='Completed' for a in actions if a[1] in closed)


def test_kpis_within_bounds():
    with closing(connection()) as conn:
        result=summary(conn,date(2026,11,29))
        assert result['total_changes']==650
        assert 0<=result['closure_rate']<=1
        assert result['closed_changes']<=result['approved_changes']<=result['total_changes']
        assert 0<=result['overdue_actions']<=result['open_actions']
        assert result['avg_approval_days']>0


def test_filtered_cohort_is_subset():
    with closing(connection()) as conn:
        total=summary(conn,date(2026,11,29))
        subset=summary(conn,date(2026,11,29),plants=['Orion'], priorities=['Critical'])
        assert 0<subset['total_changes']<total['total_changes']
        assert subset['open_actions']<=total['open_actions']


def test_earlier_snapshot_does_not_have_more_closed_changes():
    with connection() as conn:
        old=summary(conn,date(2026,1,1))
        new=summary(conn,date(2026,11,29))
        assert old['total_changes']<=new['total_changes']
        assert old['closed_changes']<=new['closed_changes']


def test_sql_views_and_department_count():
    with connection() as conn:
        departments=conn.execute('SELECT department FROM v_department_performance').fetchall()
        assert len(departments)==6
        assert conn.execute('SELECT COUNT(*) FROM v_changes').fetchone()[0]==650
        assert conn.execute('SELECT COUNT(*) FROM v_actions').fetchone()[0]==1646


def test_no_real_company_names_in_data():
    changes, _, _=make_dataset(45)
    assert all('mitsubishi' not in c[1].lower() for c in changes)
    assert all(c[-1]=='SYNTHETIC' for c in changes)


def test_missing_timestamps_are_sql_null_and_not_closed():
    with connection() as conn:
        assert conn.execute("SELECT COUNT(*) FROM changes WHERE closed_at = ''").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM changes WHERE closed_at IS NULL").fetchone()[0] > 0
        assert conn.execute("SELECT COUNT(*) FROM approvals WHERE decided_at IS NULL").fetchone()[0] > 0
        assert conn.execute("SELECT COUNT(*) FROM actions WHERE completed_at IS NULL").fetchone()[0] > 0
        kpi = summary(conn, date(2026,11,29))
        assert kpi['closed_changes'] == 450
        assert kpi['open_actions'] == 159
        assert kpi['overdue_actions'] == 137
