from fractions import Fraction as F
from pathlib import Path
import re

import pytest

from paper_lab.build import build
from aisle_entry_search import before_aisle_entry_search
from shelf_joint_exposure import PATH, before_shelf_joint_exposure, receipt, shelf_joint_exposure_hash

ROOT=Path(__file__).resolve().parents[1]
ROUTES=({1, 2}, {3, 4})


def evaluate(positions):
    views = [F(sum(rack in route for route in ROUTES), len(ROUTES)) for rack in positions]
    counts = [len(set(positions) & route) for route in ROUTES]
    chance = sum(F(k, 1+k) / len(ROUTES) for k in counts)
    return views, chance


def test_same_per_rack_exposure_can_have_different_category_demand():
    side = evaluate([1, 2])
    separate = evaluate([1, 3])
    assert side == ([F(1, 2), F(1, 2)], F(1, 3))
    assert separate == ([F(1, 2), F(1, 2)], F(1, 2))


def test_guide_retains_fixed_counts_and_labels_non_field_evidence(tmp_path):
    receipt_ = receipt(ROOT)
    data = (ROOT / PATH).read_bytes()
    data = before_aisle_entry_search(ROOT, PATH, data)
    prior = before_shelf_joint_exposure(ROOT, PATH, data)
    assert b'id="substitute-joint-exposure"' not in prior
    assert shelf_joint_exposure_hash(ROOT, PATH, receipt_['before']['blob'], 'blob') == receipt_['after']['blob']
    with pytest.raises(AssertionError):
        before_shelf_joint_exposure(ROOT, PATH, data + b'\n')
    assert len(build(root=ROOT, site_dir=tmp_path)) == 124
    html = (tmp_path / 'guides/store-layout-fixed-counts.html').read_text()
    assert 'href="#substitute-joint-exposure"' in html
    section = re.search(r'<span id="substitute-joint-exposure"></span>(.*?)どの条件を守るかで、比べる解法を変える', html, re.S)[1]
    for s in ('場所の確率は変わらないと仮定', '実店舗の増収ではありません', 'カテゴリA・Bを1本ずつ',
              '連続して置く条件は課しません', '1/2 × 2/3 + 1/2 × 0 = 1/3',
              '1/2 × 1/2 + 1/2 × 1/2 = 1/2', '全店の売上や粗利の変化ではありません'):
        assert s in section
