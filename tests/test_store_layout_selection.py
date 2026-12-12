"""The shelf-move example separates the observed comparison from the assumed effect."""
from pathlib import Path
import re

import pytest

from aisle_entry_search import PATH, before_store_layout_selection, store_layout_selection_receipt
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]


def test_observed_sales_fit_two_different_shelf_effects():
    section = store_layout_selection_receipt(ROOT)["insertion"]
    before_move, after_move, before_control, after_control, reported_difference = map(
        int, re.findall(r"(\d+)万円", section.split("|", 1)[0])
    )
    assert (after_move - before_move) - (after_control - before_control) == reported_difference == 10
    rows = re.findall(r"\| (\d+)万円 \| (\d+)万円 \| (?:＋(\d+)万円|(0)円) \|", section)
    assert len(rows) == 2
    effects = []
    for no_move, observed, positive, zero in rows:
        assert int(observed) == after_move
        effect = int(observed) - int(no_move)
        assert effect == int(positive or zero)
        effects.append(effect)
    assert effects == [10, 0]


def test_selection_note_preserves_previous_guide_and_labels_evidence():
    raw = (ROOT / PATH).read_bytes()
    prior = before_store_layout_selection(ROOT, PATH, raw)
    anchor = 'id="why-this-shelf-and-date"'
    assert anchor not in prior.decode()
    rendered = markdown_to_html(raw.decode())
    assert rendered.count(anchor) == 1
    next_anchor = 'id="compare-catchments-not-neighboring-stores"'
    assert rendered.count(next_anchor) == 1
    section = rendered.split(anchor, 1)[1].split(next_anchor, 1)[0]
    assert '比較店でも、客が見る売場を確かめる' not in section
    assert section.count("<table>") == 1
    for text in ("第2.4.1節", "第2.4.2.2節", "架空の例", "範囲に収まることを示すものではありません",
                 "なぜその日に変えたのか", "なぜその棚や商品を選んだのか", "くじで決め"):
        assert text in section
    with pytest.raises(AssertionError):
        before_store_layout_selection(ROOT, PATH, raw.replace(b"110", b"111", 1))
