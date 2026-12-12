"""Check the synthetic layout comparison, its disclosure, and its source history."""
from pathlib import Path
import re

import pytest

from aisle_entry_search import PATH, before_store_layout_scenario, store_layout_scenario_receipt
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r"^\| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", re.MULTILINE)


def man_yen(txt):
    if txt == "0円":
        return 0
    return int(txt.removesuffix("万円").replace("−", "-").replace("＋", "+"))


def test_rankings_differ_under_worst_profit_and_worst_regret():
    r = store_layout_scenario_receipt(ROOT)
    cost = r["move_cost_man_yen"]
    scores = {name: tuple(gross - cost[name] for gross in cases)
              for name, cases in r["gross_change_man_yen"].items()}
    outcomes = {name: (man_yen(cost_cell), (man_yen(more), man_yen(less)))
                for name, cost_cell, more, less in ROW.findall(r["insertion"])
                if name in cost}
    assert outcomes == {name: (cost[name], values) for name, values in scores.items()}

    worst_profit = {name: min(values) for name, values in scores.items()}
    assert max(worst_profit, key=worst_profit.get) == "一部だけを入れ替える案B"
    best_per_case = tuple(max(values) for values in zip(*scores.values(), strict=True))
    worst_regret = {name: max(best - observed for best, observed in zip(best_per_case, values, strict=True))
                    for name, values in scores.items()}
    assert worst_regret == {"現状維持": 30, "売場を広く組み替える案A": 14, "一部だけを入れ替える案B": 18}
    assert min(worst_regret, key=worst_regret.get) == "売場を広く組み替える案A"


def test_guide_preserves_exact_prior_bytes_and_labels_the_uncertainty():
    raw = (ROOT / PATH).read_bytes()
    before = before_store_layout_scenario(ROOT, PATH, raw)
    anchor = 'id="layout-choice-under-uncertainty"'
    assert anchor not in before.decode()
    html = markdown_to_html(raw.decode())
    assert html.count(anchor) == 1
    section = html.split(anchor, 1)[1].split("棚を移す店が少ない場合", 1)[0]
    assert section.count("<table>") == 1
    for token in ("架空の例", "カテゴリごとの棚本数", "4週間", "確率は付けません",
                  "案Aは14万円、案Bは18万円、現状維持は30万円", "実店舗で黒字になる保証はありません"):
        assert token in section
    mutated = raw.replace("案Aは14万円".encode(), "案Aは13万円".encode(), 1)
    assert mutated != raw
    with pytest.raises(AssertionError):
        before_store_layout_scenario(ROOT, PATH, mutated)
