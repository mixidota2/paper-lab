"""A portfolio shift is measured in store sales, not inferred as position-only lift."""
import hashlib
import json
from pathlib import Path
from prose_preservation import historical_lab_public_guide

import pytest
from cainz_category_shelf import before_hermans_transactions, before_reynolds, display_stock_receipt, read_ids

from paper_lab.build import markdown_to_html
from prose_preservation import shelf_hermans_hash
from shelf_guide_preservation import GUIDE, before_asda, before_hermans

ROOT = Path(__file__).resolve().parents[1]
ANCHOR = 'german-store-category-effects'
DOI = 'https://doi.org/10.1016/j.jretai.2026.03.005'


def test_hermans_source_scope_limit_and_comparison():
    raw = (ROOT / GUIDE).read_bytes()
    html = markdown_to_html(raw.decode())
    assert html.count(f'id="{ANCHOR}"') == html.count(f'href="#{ANCHOR}"') == 1
    assert html.count(f'href="{DOI}"') == 2
    case = raw.decode().split(f'id="{ANCHOR}"', 1)[1].split('\n## ', 1)[0]
    for phrase in ('未改装店', '改装前54週', '再開後71週', '工事中の39週',
                   '会員カードの取引', '売上額の対数', '120カテゴリの売上が18%増え',
                   '65カテゴリは4%', '47カテゴリは6%減った', '±5%、±13%', '10%水準では有意', '週あたりの取引件数も',
                   '1取引あたりの支出に明確な差はありません', '影響のない比較対象とはみなしません',
                   '棚の位置や本数だけを変えた効果や粗利の変化は分かりません'):
        assert phrase in case


def test_case_guard_accepts_only_scoped_review():
    current = before_asda(historical_lab_public_guide(ROOT,GUIDE))
    unreviewed = current.replace('47カテゴリは6%'.encode(), '47カテゴリは7%'.encode())
    assert unreviewed != current and before_hermans(unreviewed) == unreviewed
    old = before_hermans(current)
    receipt = json.loads((ROOT / 'tests/shelf_hermans_hashes.json').read_text())
    a, b = (hashlib.sha256(x).hexdigest() for x in (old, current))
    assert a == receipt['before_sha256'] and b == receipt['after_sha256']
    asda = json.loads((ROOT / 'tests/shelf_asda_hashes.json').read_text())['files'][GUIDE]
    assert b == asda['before_sha256']
    assert shelf_hermans_hash(ROOT, GUIDE, a) == asda['after_sha256']
    with pytest.raises(AssertionError):
        shelf_hermans_hash(ROOT, GUIDE, hashlib.sha256(unreviewed).hexdigest())

def test_hermans_transaction_scope_preserves_the_preceding_guide():
    raw = (ROOT / GUIDE).read_bytes()
    raw = before_reynolds(ROOT, GUIDE, raw)
    prior = before_hermans_transactions(ROOT, GUIDE, raw)
    assert read_ids(prior) == display_stock_receipt(ROOT)['after']
    for a, b in [('±13%', '±31%'), ('表3・4・5・6', '表3・5・6'),
                 ('影響のない比較対象とはみなしません', '影響のない比較対象とみなします')]:
        mutated = raw.replace(a.encode(), b.encode(), 1)
        assert mutated != raw
        with pytest.raises(AssertionError):
            before_hermans_transactions(ROOT, GUIDE, mutated)
