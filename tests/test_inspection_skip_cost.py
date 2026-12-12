from pathlib import Path

import pytest

from joint_price_replenishment import (
    PATH, before_inspection_skip_cost, ids, inspection_budget_receipt,
)
from paper_lab.build import markdown_to_html


ROOT = Path(__file__).resolve().parents[1]


def evaluate(candidates, threshold):
    selected = [(score, problem) for score, problem in candidates if score >= threshold]
    hits = sum(problem for _, problem in selected)
    return len(selected), hits, len(selected) - hits, sum(p for _, p in candidates) - hits


def test_cost_comparison_includes_zero_event_periods():
    candidates = [(86, True)] * 18 + [(62, True)] * 2 + [(70, False)] * 8 + [(43, False)] * 72
    always, skip = evaluate(candidates, 0), evaluate(candidates, 70)
    assert always == (100, 20, 80, 0)
    assert skip == (26, 18, 8, 2)

    def cost(counts, loss):
        return counts[0] * 1_000 + counts[3] * loss

    assert cost(skip, 36_999) < cost(always, 36_999)
    assert cost(skip, 37_000) == cost(always, 37_000) == 100_000
    assert cost(skip, 37_001) > cost(always, 37_001)


def test_guide_shows_the_worked_example_and_restores_exact_prior_bytes():
    raw = (ROOT / PATH).read_bytes()
    assert ids(before_inspection_skip_cost(ROOT, PATH, raw)) == inspection_budget_receipt(ROOT)['after']
    html = markdown_to_html(raw.decode())
    anchor = 'id="inspection-skip-cost"'
    assert html.count(anchor) == 1
    _, section = html.split(anchor)
    for expected in ('100回', '20件', '80回', '26回', '18件', '8回', '2件', '37,000円', '無作為に抽出'):
        assert expected in section
    with pytest.raises(AssertionError):
        before_inspection_skip_cost(ROOT, PATH, raw.replace('37,000円'.encode(), '38,000円'.encode(), 1))
