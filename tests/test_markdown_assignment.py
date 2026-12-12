from fractions import Fraction
from pathlib import Path

import pytest

from joint_price_replenishment import PATH, before_markdown_assignment, ids, inspection_skip_cost_receipt
from paper_lab.build import markdown_to_html


ROOT = Path(__file__).resolve().parents[1]


def test_compare_all_assigned_store_days():
    days = 24
    stock = days * 12
    regular = (216, 204)
    discounted = (24, 48)
    totals = tuple(r + d for r, d in zip(regular, discounted))
    assert totals == (240, 252)
    assert tuple(stock - sold for sold in totals) == (48, 36)
    assert discounted[1] - discounted[0] == 24
    assert regular[1] - regular[0] == -12
    assert Fraction(totals[1] - totals[0], days) == Fraction(1, 2)


def test_guide_displays_assignment_and_preserves_predecessor():
    raw = (ROOT / PATH).read_bytes()
    assert ids(before_markdown_assignment(ROOT, PATH, raw)) == inspection_skip_cost_receipt(ROOT)['after']
    html = markdown_to_html(raw.decode())
    anchor = 'id="markdown-assignment-log"'
    assert html.count(anchor) == 1
    section = html.split(anchor, 1)[1].split('<h3', 2)[1]
    for expected in ('無作為', '1個も売れなかった', '割り当てた側に残し', '予定どおり', '24店舗日',
                     '240個', '252個', '48個', '36個', '0.5個', '著者が店舗で実施した試験ではありません'):
        assert expected in section
    with pytest.raises(AssertionError):
        before_markdown_assignment(ROOT, PATH, raw.replace(b'252', b'253', 1))
