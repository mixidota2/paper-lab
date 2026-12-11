"""The guide is an accounting example, not an estimate of the shelf effect."""
from pathlib import Path
import importlib.util
import json

import pytest

from aisle_entry_search import PATH, before_store_layout_margin, identities
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("store_layout_margin_example", ROOT / "tools/store_layout_margin_example.py")
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


def test_sales_growth_does_not_guarantee_gross_margin():
    assert model.compare(60_000) == {
        "sales_change": 60_000,
        "a_gross_change": 24_000,
        "b_gross_change": -24_000,
        "store_gross_change": 0,
        "after_move_cost": -12_000,
        "maximum_b_loss_for_break_even": 30_000,
    }
    assert model.compare(30_000)["after_move_cost"] == 0
    assert model.compare(20_000)["after_move_cost"] == 4_000
    assert model.compare(30_001)["after_move_cost"] < 0
    assert model.compare(29_999)["after_move_cost"] > 0
    with pytest.raises(ValueError):
        model.compare(-1)


def test_guide_is_limited_to_the_synthetic_four_weeks():
    raw = (ROOT / PATH).read_bytes()
    r = json.loads((ROOT / "tests/store_layout_margin_receipt.json").read_text())
    assert identities(before_store_layout_margin(ROOT, PATH, raw)) == r["before"]
    rendered = markdown_to_html(raw.decode())
    anchor = 'id="storewide-margin-after-move"'
    assert rendered.count(anchor) == 1
    content = rendered.split(anchor, 1)[1].split('棚を移す店が少ない場合', 1)[0]
    for token in ("架空の例", "同じ4週間", "＋6万円", "1万2,000円の赤字",
                  "売上の減少が3万円", "実店舗での効果やそれ以降の収支ではありません"):
        assert token in content
    bad = raw.replace("売上の減少が3万円".encode(), "売上の減少が4万円".encode(), 1)
    assert bad != raw
    with pytest.raises(AssertionError):
        before_store_layout_margin(ROOT, PATH, bad)
