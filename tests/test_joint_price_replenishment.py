from pathlib import Path
from subprocess import check_output

import pytest

from joint_price_replenishment import PATH, before_joint_price_replenishment, ids, joint_price_replenishment_hash
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
BASE = '5b64d8bd61ba698b195abc4e2fb9353d5552a65e'
ANCHOR = 'joint-price-replenishment-simulation'


def test_only_scope_checked_insertion_changes_replenishment_guide():
    original = check_output(['git', 'show', f'{BASE}:{PATH}'], cwd=ROOT)
    raw = (ROOT / PATH).read_bytes()
    assert before_joint_price_replenishment(ROOT, PATH, raw) == original
    for alg, digest in ids(original).items():
        assert joint_price_replenishment_hash(ROOT, PATH, digest, alg) == ids(raw)[alg]
    with pytest.raises(AssertionError):
        before_joint_price_replenishment(ROOT, PATH, raw.replace(b'69.7%', b'79.7%', 1))
    with pytest.raises(AssertionError):
        before_joint_price_replenishment(ROOT, PATH, raw + b'\n')


def test_simulation_case_does_not_mix_with_field_evidence(tmp_path):
    assert len(build(root=ROOT, site_dir=tmp_path)) == 125
    html = (tmp_path / 'guides/forecast-to-replenishment.html').read_text()
    marker = f'<span id="{ANCHOR}"></span>'
    assert html.count(marker) == 1
    before, text = html.split(marker, 1)
    assert before.rindex('店舗で試す前に、同じ条件で現行方式を上回るか確かめる') > before.index('企業は何を試し、私たちはどこまで確かめたか')
    case = text.split('2個売り切れた日の記録だけでは', 1)[0]
    for token in (
        '需要を模擬した100通りで方策を選び、別の100通りで採点',
        '新しい方策で実際に商品を売った成績ではありません',
        '64.0%から69.7%', '100から148.0', '100から112.0', '73.6%から67.8%',
        'この結果を実際の増益率として使うことはできません',
        'https://arxiv.org/html/2612.00913v1#S6.T3',
    ):
        assert token in case
