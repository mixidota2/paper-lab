"""Walmart's year-on-year case is not a causal estimate of moving shelves."""
from pathlib import Path

import pytest

from cainz_category_shelf import PATH, before_reynolds, hermans_transactions_receipt, read_ids
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]

def test_company_case_keeps_the_two_windows_and_the_control_limit():
    raw = (ROOT / PATH).read_bytes()
    old = before_reynolds(ROOT, PATH, raw)
    assert read_ids(old) == hermans_transactions_receipt(ROOT)['after']
    text = raw.decode()
    case = text.split('id="reynolds-aisle-order"', 1)[1].split('<span', 1)[0]
    assert '変更後26週で前年同期より21%増えた' in case
    assert '別の52週の集計では前年比10%増' in case
    assert '変更しなかった比較店' in case and '粗利' in case
    html = markdown_to_html(text)
    assert html.count('id="reynolds-aisle-order"') == html.count('href="#reynolds-aisle-order"') == 1
    for old, new in [('26週', '52週'), ('前年同期より21%', '比較店より21%')]:
        mutated = raw.replace(old.encode(), new.encode(), 1)
        assert mutated != raw
        with pytest.raises(AssertionError):
            before_reynolds(ROOT, PATH, mutated)
