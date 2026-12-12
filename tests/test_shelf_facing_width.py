from pathlib import Path
import re

import pytest

from paper_lab.build import markdown_to_html
from shelf_facing_width import PATH, before_shelf_facing_width, ids, receipt

ROOT = Path(__file__).resolve().parents[1]


def test_facing_example_enumerates_legal_counts_and_checks_space_and_a_case():
    raw = (ROOT / PATH).read_bytes()
    old = before_shelf_facing_width(ROOT, PATH, raw)
    added = receipt(ROOT)['insertion']
    assert 'facing-width-and-replenishment' not in old.decode()
    assert ids(raw) == receipt(ROOT)['after']
    with pytest.raises(AssertionError):
        before_shelf_facing_width(ROOT, PATH, raw.replace(b'10 cm', b'11 cm', 1))
    rows = re.findall(r'\| (\d)面 \| (\d)面 \| (\d+) cm \| (\d)個 \| (収まる|収まらない) \|', added)
    assert [int(row[1]) for row in rows] == list(range(1, 4))
    for narrow, wide, width, holds, judgement in rows:
        a, b, cm, units = map(int, (narrow, wide, width, holds))
        assert a+b == 4 and a >= 1 and b >= 1
        assert cm == a*6+b*18
        assert units == b*2
        assert (cm <= 50) == (judgement == '収まる')
        assert not (cm <= 50 and units >= 6)
    assert 6-2*2 == 2 and (6+3*18)-50 == 10


def test_public_shelf_guide_keeps_trial_and_paper_evidence_separate():
    html = markdown_to_html((ROOT / PATH).read_text())
    assert html.count('id="facing-width-and-replenishment"') == 1
    section = html.split('id="facing-width-and-replenishment"', 1)[1].split('id="core-kim-facing-transfer"', 1)[0]
    for token in (
        'レシート168日分', '27部門', '18,400商品', '補充回数が計算上30.1%減りました',
        '実際の棚で面数を変え、作業時間や粗利を測った結果ではありません',
        '補充回数が42%減る一方、欠品率は従来の1.22倍',
        'トライアルの3店舗', '58.8%', '作業件数は公表されておらず',
        '棚割りや端末を変えた効果ではありません',
        'https://orsj.org/wp-content/corsj/or58-9/or58_9_540.pdf#page=5',
        'https://orsj.org/wp-content/corsj/or58-9/or58_9_540.pdf#page=3',
        '<td style="text-align: right;">60 cm</td>',
    ):
        assert token in section
