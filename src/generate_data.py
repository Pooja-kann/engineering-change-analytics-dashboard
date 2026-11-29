
"""Generate deterministic, fictional engineering-change workflow data.

No real company, customer, employee, or product information is used.
"""
from __future__ import annotations

import argparse
import csv
from contextlib import closing
from datetime import date, datetime, timedelta
from pathlib import Path
import random
import sqlite3

REFERENCE_DATE = date(2026, 11, 29)
DEPARTMENTS = ('Design Engineering', 'Manufacturing', 'Quality', 'Supply Chain', 'Program Management', 'Configuration Management')
PLANTS = ('Orion', 'Atlas', 'Summit')  # fictional locations
CATEGORIES = ('Design Revision', 'Process Improvement', 'Supplier Substitution', 'Compliance Update', 'Documentation')
PRIORITIES = ('Low', 'Medium', 'High', 'Critical')
PRIORITY_WEIGHTS = (16, 46, 29, 9)
OWNERS = {d: [f'{d.split()[0].upper()}-{i:02d}' for i in range(1, 6)] for d in DEPARTMENTS}


def iso(dt):
    return dt.isoformat(timespec='seconds') if dt else ''


def make_dataset(n: int = 650, seed: int = 20261129, as_of: date = REFERENCE_DATE):
    if n < 30:
        raise ValueError('At least 30 changes are required for meaningful sample analytics')

    rng = random.Random(seed)
    changes, approvals, actions = [], [], []
    as_of_dt = datetime.combine(as_of, datetime.min.time()).replace(hour=17)

    for i in range(1, n + 1):
        cid = f'EC-{i:05d}'

        start = as_of_dt - timedelta(
            days=rng.randint(18, 420),
            hours=rng.randint(0, 18)
        )

        submitted = start + timedelta(days=rng.randint(0, 8))
        priority = rng.choices(PRIORITIES, weights=PRIORITY_WEIGHTS)[0]
        lead = rng.choice(DEPARTMENTS)
        plant = rng.choice(PLANTS)
        category = rng.choice(CATEGORIES)

        required = rng.randint(2, 4)

        if priority == 'Critical':
            required = 4

        stages = rng.sample(
            [d for d in DEPARTMENTS if d != lead],
            required
        )

        # Each workflow proceeds through ordered departmental reviews.
        cursor = submitted
        approved_all = True
        rejection = False
        stages_completed = 0
        expected_closure = None

        for j, dept in enumerate(stages, 1):
            aid = f'APR-{i:05d}-{j}'
            assigned = cursor + timedelta(hours=rng.randint(2, 30))

            # Department-specific delay creates plausible,
            # non-uniform bottlenecks.
            typical = {
                'Design Engineering': 4,
                'Manufacturing': 5,
                'Quality': 8,
                'Supply Chain': 11,
                'Program Management': 3,
                'Configuration Management': 6
            }[dept]

            delay = max(
                1,
                int(rng.gauss(typical, typical * .48))
            )

            if priority == 'Critical':
                delay = max(1, round(delay * .7))

            decision_at = assigned + timedelta(
                days=delay,
                hours=rng.randint(0, 20)
            )

            due_at = assigned + timedelta(
                days={
                    'Low': 13,
                    'Medium': 10,
                    'High': 7,
                    'Critical': 4
                }[priority]
            )

            if assigned > as_of_dt:
                # No future approvals are emitted;
                # remaining stages are not yet assigned.
                approved_all = False
                break

            if decision_at > as_of_dt or (
                rng.random() < .055 and j > 1
            ):
                approvals.append((
                    aid,
                    cid,
                    j,
                    dept,
                    OWNERS[dept][rng.randrange(5)],
                    iso(assigned),
                    iso(due_at),
                    '',
                    'Pending',
                    ''
                ))

                approved_all = False
                break

            decision = (
                'Rejected'
                if rng.random() < .023
                else 'Approved'
            )

            approvals.append((
                aid,
                cid,
                j,
                dept,
                OWNERS[dept][rng.randrange(5)],
                iso(assigned),
                iso(due_at),
                iso(decision_at),
                decision,
                '' if decision != 'Rejected' else 'Revision required'
            ))

            stages_completed += 1
            cursor = decision_at

            if decision == 'Rejected':
                rejection = True
                approved_all = False
                break

        approved_at = (
            cursor
            if approved_all and not rejection
            else None
        )

        closed_at = None

        if rejection:
            status = 'Rejected'

        elif approved_all and approved_at is not None:
            expected_closure = approved_at + timedelta(
                days=rng.randint(1, 18)
            )

            if (
                expected_closure <= as_of_dt
                and rng.random() < .87
            ):
                status = 'Closed'
                closed_at = expected_closure

            else:
                status = 'Approved'

        else:
            status = (
                'In Review'
                if stages_completed > 0
                else 'Submitted'
            )

        # Actions represent implementation follow-ups;
        # they are distinct from reviews.
        num_actions = rng.randint(1, 4)

        for k in range(1, num_actions + 1):
            dept = rng.choice(DEPARTMENTS)

            opened = submitted + timedelta(
                days=rng.randint(0, 7)
            )

            if opened > as_of_dt:
                opened = submitted

            due = opened + timedelta(
                days=rng.randint(7, 36)
            )

            if closed_at:
                # Closed changes cannot have open
                # implementation actions.
                resolution = min(
                    closed_at,
                    opened + timedelta(days=rng.randint(3, 26))
                )

            elif status == 'Rejected':
                resolution = min(
                    cursor,
                    opened + timedelta(days=rng.randint(1, 12))
                )

            elif (
                rng.random() < .63
                and opened + timedelta(days=2) <= as_of_dt
            ):
                resolution = min(
                    as_of_dt - timedelta(days=rng.randint(0, 2)),
                    opened + timedelta(days=rng.randint(2, 24))
                )

            else:
                resolution = None

            if resolution and resolution < opened:
                resolution = opened

            actions.append((
                f'ACT-{i:05d}-{k}',
                cid,
                dept,
                OWNERS[dept][rng.randrange(5)],
                f'Implementation follow-up {k}',
                iso(opened),
                iso(due),
                iso(resolution),
                'Completed' if resolution else 'Open'
            ))

        changes.append((
            cid,
            f'Synthetic engineering change {i:05d}',
            category,
            priority,
            plant,
            lead,
            iso(start),
            iso(submitted),
            iso(approved_at),
            iso(closed_at),
            status,
            required,
            'SYNTHETIC'
        ))

    return changes, approvals, actions


SCHEMA = '''
PRAGMA foreign_keys = ON;

CREATE TABLE changes (
 change_id TEXT PRIMARY KEY, title TEXT NOT NULL, category TEXT NOT NULL,
 priority TEXT NOT NULL, plant TEXT NOT NULL, lead_department TEXT NOT NULL,
 created_at TEXT NOT NULL, submitted_at TEXT NOT NULL, approved_at TEXT,
 closed_at TEXT, status TEXT NOT NULL, required_approvals INTEGER NOT NULL,
 data_classification TEXT NOT NULL CHECK(data_classification = 'SYNTHETIC')
);

CREATE TABLE approvals (
 approval_id TEXT PRIMARY KEY, change_id TEXT NOT NULL REFERENCES changes(change_id),
 stage_number INTEGER NOT NULL, department TEXT NOT NULL, reviewer_id TEXT NOT NULL,
 assigned_at TEXT NOT NULL, due_at TEXT NOT NULL, decided_at TEXT,
 decision TEXT NOT NULL CHECK(decision IN ('Approved','Rejected','Pending')),
 notes TEXT NOT NULL
);

CREATE TABLE actions (
 action_id TEXT PRIMARY KEY, change_id TEXT NOT NULL REFERENCES changes(change_id),
 department TEXT NOT NULL, owner_id TEXT NOT NULL, description TEXT NOT NULL,
 opened_at TEXT NOT NULL, due_at TEXT NOT NULL, completed_at TEXT,
 status TEXT NOT NULL CHECK(status IN ('Open','Completed'))
);

CREATE INDEX idx_changes_submitted ON changes(submitted_at);
CREATE INDEX idx_changes_plant_status ON changes(plant,status);
CREATE INDEX idx_approvals_dept ON approvals(department,decision);
CREATE INDEX idx_actions_dept_status ON actions(department,status);
'''


COLUMNS = {
    'changes': (
        'change_id',
        'title',
        'category',
        'priority',
        'plant',
        'lead_department',
        'created_at',
        'submitted_at',
        'approved_at',
        'closed_at',
        'status',
        'required_approvals',
        'data_classification'
    ),

    'approvals': (
        'approval_id',
        'change_id',
        'stage_number',
        'department',
        'reviewer_id',
        'assigned_at',
        'due_at',
        'decided_at',
        'decision',
        'notes'
    ),

    'actions': (
        'action_id',
        'change_id',
        'department',
        'owner_id',
        'description',
        'opened_at',
        'due_at',
        'completed_at',
        'status'
    ),
}


def write_data(output: Path, n: int, seed: int, as_of: date):
    output.mkdir(parents=True, exist_ok=True)

    datasets = dict(
        zip(COLUMNS, make_dataset(n, seed, as_of))
    )

    for name, rows in datasets.items():
        with (output / f'{name}.csv').open(
            'w',
            newline='',
            encoding='utf-8'
        ) as f:
            writer = csv.writer(f)
            writer.writerow(COLUMNS[name])
            writer.writerows(rows)

    db = output / 'engineering_changes.sqlite'

    if db.exists():
        db.unlink()

    # Explicitly close SQLite connections after use.
    # This prevents Windows temporary-file locking errors.
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.executescript(SCHEMA)

        for name, rows in datasets.items():
            placeholders = ','.join(
                ['?'] * len(COLUMNS[name])
            )

            time_columns = {
                'changes': {'approved_at', 'closed_at'},
                'approvals': {'decided_at'},
                'actions': {'completed_at'}
            }[name]

            normalized = [
                tuple(
                    None
                    if value == '' and col in time_columns
                    else value
                    for col, value in zip(COLUMNS[name], record)
                )
                for record in rows
            ]

            conn.executemany(
                f'INSERT INTO {name} VALUES ({placeholders})',
                normalized
            )

    return {
        name: len(rows)
        for name, rows in datasets.items()
    }


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)

    ap.add_argument(
        '--count',
        type=int,
        default=650
    )

    ap.add_argument(
        '--seed',
        type=int,
        default=20261129
    )

    ap.add_argument(
        '--as-of',
        type=date.fromisoformat,
        default=REFERENCE_DATE
    )

    ap.add_argument(
        '--output',
        type=Path,
        default=Path(__file__).resolve().parents[1] / 'data'
    )

    args = ap.parse_args()

    print(
        write_data(
            args.output,
            args.count,
            args.seed,
            args.as_of
        )
    )
