"""Check the information boundary and unequal comparison windows."""
from pathlib import Path
import runpy

import pytest

from joint_price_replenishment import PATH, before_observed_order_prefix, ids, order_time_inventory_receipt
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]


def test_later_order_does_not_supply_an_earlier_unknown_lead_time():
    env = runpy.run_path(str(ROOT / 'tools/observed_order_prefix_example.py'))
    order, prefix, replay = env['Order'], env['observed_prefix'], env['replay']
    records = [order(1, 3), order(2, 7), order(3, 4)]
    leads = prefix(records, 6)
    assert leads == [2] and prefix(records, 7) == [2, 5, 1]
    values = [4, 3, 6, 4, 2, 5]
    a, b = replay(values, leads, 5, 6), replay(values, leads, 2, 10)
    costs = lambda trace: sum(x['cost'] for x in trace)
    assert (len(a), len(b), costs(a), costs(b)) == (2, 4, 6, 70)
    assert (costs(a[:2]), costs(b[:2])) == (6, 3)
    # Taking all arrived orders, though one earlier order is missing, changes the result.
    invalid = [o.received - o.placed for o in records if o.received <= 6]
    assert invalid == [2, 1] and replay(values, invalid, 5, 6) != a


def test_guide_keeps_original_methods_and_explains_why_toy_order_flips():
    raw = (ROOT / PATH).read_bytes()
    restored = before_observed_order_prefix(ROOT, PATH, raw)
    assert ids(restored) == order_time_inventory_receipt(ROOT)['after']
    rendered = markdown_to_html(raw.decode())
    assert rendered.count('id="observed-order-lead-time-prefix"') == 1
    for term in ('104.884', '100.662', 'Aが3、Bが17.5', 'Aが3、Bが1.5',
                 '3件目が先に届いていても', '長期でも優れると示した例ではありません'):
        assert term in rendered
    for first, later in [('100.662', '100.661'), ('Bが1.5', 'Bが2.5')]:
        candidate = raw.replace(first.encode(), later.encode(), 1)
        assert candidate != raw
        with pytest.raises(AssertionError):
            before_observed_order_prefix(ROOT, PATH, candidate)
