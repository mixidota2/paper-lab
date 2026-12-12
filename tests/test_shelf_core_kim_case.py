from pathlib import Path
import re

import pytest

from cainz_category_shelf import before_cainz_category_shelf
from paper_lab.build import build
from shelf_core_kim_case import PATH, before_shelf_core_kim_case, receipt, shelf_core_kim_hash

ROOT = Path(__file__).resolve().parents[1]


def test_scoped_revision_reverses_exactly_and_preserves_claim_boundaries(tmp_path):
    raw = before_cainz_category_shelf(ROOT, PATH, (ROOT / PATH).read_bytes())
    row = receipt(ROOT)
    old = before_shelf_core_kim_case(ROOT, PATH, raw)
    assert len(row['insertions']) == 2
    assert 'core-kim-facing-transfer' not in old.decode()
    with pytest.raises(AssertionError):
        before_shelf_core_kim_case(ROOT, PATH, raw + b'\n')
    assert shelf_core_kim_hash(ROOT, PATH, row['before']['blob'], 'blob') == row['after']['blob']
    assert len(build(root=ROOT, site_dir=tmp_path)) == 125
    html = (tmp_path / 'guides/shelf-decisions.html').read_text()
    assert html.count('id="core-kim-facing-transfer"') == 1
    assert 'href="#core-kim-facing-transfer"' in html
    section = re.search(r'<span id="core-kim-facing-transfer"></span>(.*?)<span id="placement"></span>', html, re.S)[1]
    for phrase in ('食品スーパー16店', '13週間', '6店では', '4週間', '使った10店',
                   '商品ごとの週次販売データ', '固定効果', '変更中に21.2%', '元に戻した後に27.6%',
                   '販売額と販売数量のどちら', '粗利は確認できません', '店内で移した試験ではありません',
                   '独立した追試には数えません', '面数を元に戻した後も観測を続けます'):
        assert phrase in section
