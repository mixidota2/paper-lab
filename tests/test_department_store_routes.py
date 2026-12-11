"""Department store movement, not causal evidence of repositioning fixed shelves."""
from pathlib import Path

import pytest

from aisle_entry_search import PATH, before_department_store_routes, identities, receipt
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]


def test_department_store_scope_and_reversible_exact_evidence():
    raw = (ROOT / PATH).read_bytes()
    assert identities(before_department_store_routes(ROOT, PATH, raw)) == receipt(ROOT)['after']
    rendered = markdown_to_html(raw.decode())
    assert rendered.count('id="department-store-remodel-routes"') == rendered.count('href="#department-store-remodel-routes"') == 1
    case = rendered.split('id="department-store-remodel-routes"', 1)[1].split('店舗で試すときの記録手順', 1)[0]
    for term in ('35人','36人','21.8回から13.9回','93店から91店',
                 '複数の階の店に分散','階の数が何階増えたかは分かりません',
                 '商品をどれだけ長く見たかではありません','改装だけが回遊を変えたとは判断できません'):
        assert term in case
    for old, new in [('13.9回','12.9回'), ('改装だけが回遊を変えたとは判断できません','改装だけで回遊を変えました')]:
        mutated = raw.replace(old.encode(), new.encode(), 1)
        assert mutated != raw
        with pytest.raises(AssertionError):
            before_department_store_routes(ROOT, PATH, mutated)
