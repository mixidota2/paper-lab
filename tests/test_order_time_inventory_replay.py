"""Checks for the guide's synthetic order-time source-state replay."""
from pathlib import Path
import re
import sqlite3
from subprocess import check_output

import pytest

from joint_price_replenishment import PATH, before_order_time_inventory, order_time_inventory_receipt
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
BASE = '405c2eb418762a8911cfa053497956df6396fcaf'
ANCHOR = 'order-time-inventory-replay'
SQL = """
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY store_id, item_id
        ORDER BY effective_at DESC, available_at DESC, revision_id DESC
    ) AS version_rank
    FROM records
    WHERE effective_at <= @cutoff AND available_at <= @cutoff
)
SELECT quantity FROM ranked
WHERE version_rank = 1 AND is_withdrawn = 0
  AND store_id = 1 AND item_id = 1
"""
# Hours in the same JST calendar day; zero quantity is not absence of a row.
SAMPLE = (
    (1, 1, '08:00', '08:01', 1, 12, 0),
    (1, 1, '08:00', '10:30', 2, 0, 0),
    (1, 1, '08:55', '11:15', 3, None, 1),
)
OTHER_STATES = (
    (2, 1, '09:00', '09:00', 9, 99, 0),
    (1, 2, '09:00', '09:00', 9, 93, 0),
)
# Visible record about a future point in time, outside the evaluation cutoff.
FUTURE_STATE = (1, 1, '12:05', '08:05', 8, 44, 0)
EXPECTED = (('07:59', '記録なし', []),
            ('09:00', '12個', [(12,)]),
            ('10:29', '12個', [(12,)]),
            ('10:30', '0個', [(0,)]),
            ('11:15', '有効な記録なし', []))


def replay(cutoff, sql=SQL, rows=SAMPLE):
    # Exercise the window function in SQLite; the test makes no BigQuery calls.
    with sqlite3.connect(':memory:') as db:
        db.execute("""
            CREATE TABLE records (
                store_id INTEGER, item_id INTEGER, effective_at TEXT,
                available_at TEXT, revision_id INTEGER, quantity INTEGER,
                is_withdrawn INTEGER
            )
        """)
        db.executemany('INSERT INTO records VALUES (?, ?, ?, ?, ?, ?, ?)', rows)
        return db.execute(sql, {'cutoff': cutoff}).fetchall()


@pytest.mark.parametrize('time,description,quantity', EXPECTED)
def test_guide_rows_are_the_cutoff_query_results(time, description, quantity):
    insertion = order_time_inventory_receipt(ROOT)['insertion']
    assert re.search(r'^\| ' + re.escape(time.lstrip('0')) + r' \| ' + re.escape(description) + r' \|', insertion, re.M)
    assert replay(time) == quantity


@pytest.mark.parametrize('time,old,new', [
    ('09:00', ' AND available_at <= @cutoff', ''),
    ('09:00', 'effective_at <= @cutoff AND ', ''),
    ('10:30', 'available_at DESC', 'available_at ASC'),
    ('11:15', 'available_at <= @cutoff', 'available_at <= @cutoff AND is_withdrawn = 0'),
])
def test_missing_boundary_or_premature_tombstone_filter_changes_result(time, old, new):
    assert old in SQL
    rows = SAMPLE + (FUTURE_STATE,) + OTHER_STATES
    assert replay(time, SQL.replace(old, new, 1), rows) != replay(time, rows=rows)


def test_equal_source_times_use_revision_id_within_store_and_item():
    tied_correction = (1, 1, '08:00', '10:30', 7, 8, 0)
    rows = SAMPLE + (tied_correction,) + OTHER_STATES
    assert replay('10:30', rows=rows) == [(8,)]
    assert replay('10:30', sql=SQL.replace('revision_id DESC', 'revision_id ASC'), rows=rows) == [(0,)]
    assert replay('10:30', sql=SQL.replace('PARTITION BY store_id, item_id', ''), rows=rows) != [(8,)]


def test_cutoff_section_restores_exact_history_and_builds(tmp_path):
    raw = (ROOT / PATH).read_bytes()
    old = check_output(['git', 'show', f'{BASE}:{PATH}'], cwd=ROOT)
    assert before_order_time_inventory(ROOT, PATH, raw) == old
    for other in (raw + b'\n', raw.replace(b'10:29', b'10:28', 1)):
        with pytest.raises(AssertionError):
            before_order_time_inventory(ROOT, PATH, other)
    assert len(build(root=ROOT, site_dir=tmp_path)) == 124
    html = (tmp_path / 'guides/forecast-to-replenishment.html').read_text()
    marker = f'<span id="{ANCHOR}"></span>'
    assert html.count(marker) == 1
    section = html.split(marker, 1)[1].split('手法の実装を追うときは', 1)[0]
    for value in ('<table>', '0個', '有効な記録なし', 'table-snapshots-intro',
                  'bitemporal-inventory-replay.html'):
        assert value in section
