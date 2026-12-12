"""Check the guide's synthetic product identity contract using SQLite."""
from pathlib import Path
import sqlite3

import pytest

from joint_price_replenishment import PATH, before_product_code_as_of
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]
SALES = (
    ('r1', 'register', '077', '09:00', 5),
    ('w1', 'web', '077', '09:00', 2),
    ('r2', 'register', '099', '09:00', 1),
)
# The first interval is business validity; the second is downstream availability.
HISTORY = (
    ('register', '077', 'A', '00:00', None, '08:00', '12:00'),
    ('register', '077', 'B', '00:00', None, '12:00', None),
    ('web', '077', 'C', '00:00', None, '08:00', None),
)
CONFLICT = ('register', '077', 'D', '00:00', None, '12:00', None)
FUTURE = ('register', '077', 'E', '09:01', None, '08:00', None)
SQL = """
SELECT s.line, s.quantity,
    CASE COUNT(DISTINCT m.product)
      WHEN 0 THEN 'unresolved'
      WHEN 1 THEN MIN(m.product)
      ELSE 'ambiguous'
    END AS product
FROM sales as s
LEFT JOIN mapping as m ON s.source = m.source AND s.key = m.key
    AND m.valid_from <= s.sold_at
    AND (m.valid_until IS NULL OR s.sold_at < m.valid_until)
    AND m.available_from <= :cutoff
    AND (m.available_until IS NULL OR :cutoff < m.available_until)
GROUP BY s.line, s.quantity
ORDER BY s.line
"""


def replay(cutoff, history, sql=SQL):
    with sqlite3.connect(':memory:') as db:
        db.executescript("""
            CREATE TABLE sales (
                line TEXT PRIMARY KEY, source TEXT, key TEXT, sold_at TEXT, quantity INTEGER
            );
            CREATE TABLE mapping (
                source TEXT, key TEXT, product TEXT,
                valid_from TEXT, valid_until TEXT, available_from TEXT, available_until TEXT
            );
        """)
        db.executemany('INSERT INTO sales VALUES (?, ?, ?, ?, ?)', SALES)
        db.executemany('INSERT INTO mapping VALUES (?, ?, ?, ?, ?, ?, ?)', history)
        return db.execute(sql, {'cutoff': cutoff}).fetchall()


def test_replay_counts_each_sale_once_and_keeps_unmatched_and_conflicting_rows():
    for cutoff, rows, first in (
        ('10:00', HISTORY, 'A'),
        ('11:59', HISTORY, 'A'),
        ('12:00', HISTORY, 'B'),
        ('13:00', HISTORY, 'B'),
        ('13:00', HISTORY + (CONFLICT,), 'ambiguous'),
        ('13:00', HISTORY + (FUTURE,), 'B'),
        ('13:00', HISTORY + (HISTORY[1],), 'B'),
    ):
        result = replay(cutoff, rows)
        assert result == [('r1', 5, first), ('r2', 1, 'unresolved'), ('w1', 2, 'C')]
        assert sum(row[1] for row in result) == sum(row[4] for row in SALES) == 8
    all_versions = replay('13:00', HISTORY, """
        SELECT s.line, s.quantity, m.product
        FROM sales as s LEFT JOIN mapping as m ON s.source = m.source AND s.key = m.key
    """)
    assert len(all_versions) == 4
    assert sum(row[1] for row in all_versions) == 13


def test_guide_renders_same_three_outcomes_and_preserves_exact_prior_version():
    current = (ROOT / PATH).read_bytes()
    previous = before_product_code_as_of(ROOT, PATH, current)
    anchor = 'id="product-code-as-of"'
    assert anchor not in previous.decode()
    page = markdown_to_html(current.decode())
    section = page.split(anchor, 1)[1].split('id="observed-order-lead-time-prefix"', 1)[0]
    assert section.count('<table>') == 1
    assert all(s in section for s in ('商品Aに5個', '商品Bに5個', '対応を決められない5個', '対応なし1個', '13個', 'SQLite', 'primary-foreign-keys'))
    with pytest.raises(AssertionError):
        before_product_code_as_of(ROOT, PATH, current + b'\n')
