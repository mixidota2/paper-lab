from pathlib import Path
import subprocess

import pytest

from aisle_entry_search import PATH, aisle_entry_search_hash, before_aisle_entry_search, identities
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
BASE = '548d9121dacfb0e8302cb8254bd0a68b37ca3750'
ANCHOR = 'aisle-entry-search-model'


def test_addition_preserves_exact_previous_guide_and_rejects_other_edits():
    raw = (ROOT / PATH).read_bytes()
    previous = subprocess.check_output(['git', 'show', f'{BASE}:{PATH}'], cwd=ROOT)
    assert before_aisle_entry_search(ROOT, PATH, raw) == previous
    for algorithm, expected in identities(previous).items():
        assert aisle_entry_search_hash(ROOT, PATH, expected, algorithm) == identities(raw)[algorithm]
    with pytest.raises(AssertionError):
        before_aisle_entry_search(ROOT, PATH, raw + b'\n')


def test_rendered_source_note_distinguishes_entry_model_and_store_test(tmp_path):
    assert len(build(root=ROOT, site_dir=tmp_path)) == 125
    html = (tmp_path / 'guides/store-layout-fixed-counts.html').read_text()
    marker = f'<span id="{ANCHOR}"></span>'
    assert html.count(marker) == 1
    section = html.split(marker, 1)[1].split('<span id="substitute-joint-exposure"></span>', 1)[0]
    for phrase in (
        '通路に入るかと、入った後に商品を買うか',
        '大型店2店の図面',
        '2022年のレジ取引',
        '統計的に明確ではありませんでした',
        'モデルで求めた利益',
        '店Bではスムージーだけを別の通路に置く案',
        'カテゴリごとの棚本数を固定し、既存の棚への割り当てだけを変える試験ではありません',
        '著者らは実際に配置を変えて利益を測ったわけではありません',
        'https://blog.iese.edu/wagner/files/2025/10/StoreLayout_web.pdf#page=23',
        'これはLabの提案',
    ):
        assert phrase in section
