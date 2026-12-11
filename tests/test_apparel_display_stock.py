from pathlib import Path
from subprocess import check_output

import pytest

from cainz_category_shelf import PATH, before_display_stock
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
BASE = '5f94b58b6b6a18d53dfc0fe796b2a5ec42c409d2'
ANCHOR = 'apparel-display-stock-and-facings'


def test_display_stock_evidence_can_restore_the_preceding_guide_exactly():
    raw = (ROOT / PATH).read_bytes()
    previous = check_output(['git', 'show', f'{BASE}:{PATH}'], cwd=ROOT)
    assert before_display_stock(ROOT, PATH, raw) == previous
    for mutation in (raw + b'\n', raw.replace(b'0.227', b'0.272', 1)):
        with pytest.raises(AssertionError):
            before_display_stock(ROOT, PATH, mutation)


def test_built_guide_names_the_observation_unit_and_keeps_facings_separate(tmp_path):
    assert len(build(root=ROOT, site_dir=tmp_path)) == 124
    html = (tmp_path / 'guides/shelf-decisions.html').read_text()
    marker = f'<span id="{ANCHOR}"></span>'
    assert html.count(marker) == 1
    before, section = html.split(marker, 1)
    assert 'id="core-kim-facing-transfer"' in before
    section = section.split('<span id="placement"></span>', 1)[0]
    for context in ('衣料品小売8社', 'デザインと週の組み合わせ28,364件',
                    '0.227着多い関係', '無作為に1着増やした試験ではありません',
                    '操作変数の妥当性', '粗利の変化は確認できません',
                    '店頭とバックヤードの個数', 'S0969698926002237',
                    'これはLabの提案'):
        assert context in section
    assert '増やすと0.227' not in section
