from pathlib import Path
from subprocess import check_output

import pytest

from joint_price_replenishment import PATH, before_kraft_heinz_pilot
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
BASE = 'f917155d3956299e47d5523c33658d559f8ff20a'
ANCHOR = 'kraft-heinz-shelf-availability-pilot'


def test_kraft_heinz_insertion_retains_every_previous_byte():
    raw = (ROOT / PATH).read_bytes()
    original = check_output(['git', 'show', f'{BASE}:{PATH}'], cwd=ROOT)
    assert before_kraft_heinz_pilot(ROOT, PATH, raw) == original
    for other in (raw + b'\n', raw.replace(b'5,000', b'6,000', 1)):
        with pytest.raises(AssertionError):
            before_kraft_heinz_pilot(ROOT, PATH, other)


def test_pilot_output_keeps_workflow_and_company_claims_separate(tmp_path):
    assert len(build(root=ROOT, site_dir=tmp_path)) == 124
    html = (tmp_path / 'guides/forecast-to-replenishment.html').read_text()
    marker = f'<span id="{ANCHOR}"></span>'
    assert html.count(marker) == 1
    case = html.split(marker, 1)[1].split('発注の判断を誰が行い、理論は何を保証するか', 1)[0]
    for token in (
        '需要予測と在庫を日次で取り込み',
        '発注量を決めて自動で注文する仕組みとしては説明されていません',
        '5,000件以上', '約300万ドル', '対応を終えた件数ではありません',
        '取り戻した売上の算出方法は載っていません',
        'その期間を売場の試行にも当てはめることはできません',
        'Kraft_Heinz_Investor_Day_Combined_FINAL2.pdf?disposition=inline#page=139',
        'これはLabの提案',
    ):
        assert token in case
