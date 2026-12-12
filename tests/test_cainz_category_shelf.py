"""Keep the Cainz pilot in category allocation and preserve the original guides."""
from hashlib import sha1, sha256
from pathlib import Path
import re

import pytest

from aisle_entry_search import before_aisle_entry_search
from cainz_category_shelf import (
    ANCHOR, PATH, before_cainz_category_shelf, before_display_stock,
    cainz_category_shelf_hash, receipt,
)
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]


def test_sidebar_is_one_exact_insertion_not_a_guide_rewrite():
    row = receipt(ROOT)
    current = (ROOT / PATH).read_bytes()
    prior = before_cainz_category_shelf(ROOT, PATH, current)
    for algorithm, digest in (
        ('sha256', lambda data: sha256(data).hexdigest()),
        ('blob', lambda data: sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()),
    ):
        assert digest(prior) == row['before'][algorithm]
        assert digest(before_display_stock(ROOT, PATH, current)) == row['after'][algorithm]
        assert cainz_category_shelf_hash(ROOT, PATH, digest(prior), algorithm) == digest(current)
        fixed = row['fixed_count_guide']
        fixed_bytes = (ROOT / fixed['path']).read_bytes()
        fixed_bytes = before_aisle_entry_search(ROOT, fixed["path"], fixed_bytes)
        assert digest(fixed_bytes) == fixed[algorithm]
        assert cainz_category_shelf_hash(ROOT, fixed['path'], digest(fixed_bytes), algorithm) == fixed[algorithm]
    for changed in (prior, current+b'\n', current.replace(b'10%', b'11%', 1)):
        with pytest.raises(AssertionError):
            before_cainz_category_shelf(ROOT, PATH, changed)


def test_rendered_cainz_pilot_preserves_section_anchors_and_evidence_boundaries(tmp_path):
    assert len(build(root=ROOT, site_dir=tmp_path)) == 125
    html = (tmp_path / 'guides/shelf-decisions.html').read_text()
    assert html.count(f'id="{ANCHOR}"') == 1
    allocation = html.index('id="allocation"')
    start = html.index(f'id="{ANCHOR}"')
    assortment = html.index('id="assortment"')
    assert allocation < start < assortment
    assert re.search(r'<p><span id="assortment"></span></p>\s*<h2[^>]*>商品を売上順に選ぶ案と、組合せで選ぶ案を比べる',html)
    block = html[start:assortment]
    for text in (
        'カテゴリごとの棚本数を固定し、置き場所だけを変える方法とは異なります。',
        '見直すカテゴリの選定は手作業でした。',
        '7店舗・9か所', '10月の5週間と改装前の6〜8月',
        '週平均売上（ECを除く）は平均で10%以上増えました。',
        '季節や販促の影響を含み、改装しなかった比較売場の具体的な数値や粗利は公表されていません。',
        '売上の差のうち、AIの提案による分は分かりません。',
        '本庄早稲田店の5%以上増は、本部が進めた別の改装',
        '2025年に報告した約10%の増収見込みは机上の試算',
        'これはLabの提案で、両社が公表した検証手順ではありません。',
    ):
        assert text in block
    for source in ('2026/12/10/26248', '2025/11/26/24535'):
        assert f'href="https://www.brainpad.co.jp/news/{source}"' in block
    fixed_html = (tmp_path / 'guides/store-layout-fixed-counts.html').read_text()
    assert ANCHOR not in fixed_html and '2026/12/10/26248' not in fixed_html
