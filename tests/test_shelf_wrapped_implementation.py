"""Retain the distinct sources and denominators behind the layout advice."""
import json
from pathlib import Path

import pytest

from paper_lab.build import markdown_to_html
from shelf_reader_followup import LAYOUT, before_shelf_wrapped_implementation, identities
from aisle_entry_search import before_aisle_entry_search
from shelf_joint_exposure import before_shelf_joint_exposure

ROOT = Path(__file__).resolve().parents[1]


def test_wrapped_insertion_preserves_every_existing_section():
    raw = (ROOT / LAYOUT).read_bytes()
    receipt = json.loads((ROOT / 'tests/shelf_wrapped_implementation_receipt.json').read_text())
    prior = before_shelf_wrapped_implementation(ROOT, raw)
    assert identities(prior) == receipt['before']
    wrapped_only = before_shelf_joint_exposure(ROOT, LAYOUT, before_aisle_entry_search(ROOT, LAYOUT, raw))
    assert identities(wrapped_only) == receipt['after']
    rendered = markdown_to_html(wrapped_only.decode())
    section = markdown_to_html(receipt['insertion'])
    assert rendered.count(section) == 1
    assert rendered.replace(section + '\n', '', 1) == markdown_to_html(prior.decode())
    assert all(fragment in section for fragment in (
        'https://doi.org/10.1186/s12966-024-01679-3', '変更後の店内図面',
        '18店で8.0m', '18店で23.8m', '全店で現地測定した距離ではありません',
        '回答前の1か月', '17店中16店', '18店中7店', '比較店15店のうち4店',
        '何店の比較店が青果を移したかは分かりません',
        '取扱品目を変えたりした場合は別に記録', '売上効果は、この研究では分からない',
    ))


@pytest.mark.parametrize(('old', 'new'), [('17店中16店', '18店中16店'), ('図面', '現地')])
def test_unreviewed_changes_do_not_become_the_historical_article(old, new):
    raw = (ROOT / LAYOUT).read_bytes()
    assert old.encode() in raw
    with pytest.raises(AssertionError):
        before_shelf_wrapped_implementation(ROOT, raw.replace(old.encode(), new.encode(), 1))
