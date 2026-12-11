from pathlib import Path
import runpy

import pytest

from joint_price_replenishment import (
    PATH, before_promotion_plan_cutoff, ids, observed_order_prefix_receipt,
)
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]


def program():
    return runpy.run_path(str(ROOT / 'tools/promotion_plan_cutoff_example.py'))


def test_availability_first_then_source_revision_and_explicit_false():
    ns = program()
    Plan, plan_at = ns['Plan'], ns['plan_at']
    r = [Plan(1, 2, 8, False), Plan(1, 1, 9, True), Plan(1, 3, 11, True)]
    assert plan_at(r, 1, 7) is None
    assert plan_at(r, 1, 8) is False
    assert plan_at(r, 1, 10) is False  # older event arrived later
    assert plan_at(r, 1, 11) is True  # exact cutoff is included
    assert plan_at(r, 2, 11) is None
    with pytest.raises(ValueError, match='conflicting revisions'):
        plan_at(r + [Plan(1, 2, 10, True)], 1, 11)


def test_compares_the_same_two_days_and_hindsight_reverses_ranking():
    assert program()['comparison']() == {
        'actual_sales': [10, 16],
        'predictions': {'ignore_plan': [10, 10], 'as_of_cutoff': [16, 10], 'later_plan': [10, 16]},
        'mae_units': {'ignore_plan': 3, 'as_of_cutoff': 6, 'later_plan': 0},
    }


def test_guide_documents_the_comparison_and_preserves_the_whole_prior_guide():
    raw = (ROOT / PATH).read_bytes()
    assert ids(before_promotion_plan_cutoff(ROOT, PATH, raw)) == observed_order_prefix_receipt(ROOT)['after']
    s = markdown_to_html(raw.decode())
    assert s.count('id="order-cutoff-promotion-plan"') == 1
    assert '各日10時までに届いた販促予定を使う' in s
    assert '「販促予定なし」と「当時の予定が不明」は別です' in s
    assert '実際に販促で何個多く売れるかは調べていません' in s
    with pytest.raises(AssertionError):
        before_promotion_plan_cutoff(ROOT, PATH, raw.replace('6個 |'.encode(), '7個 |'.encode(), 1))
