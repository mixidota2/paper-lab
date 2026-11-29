import subprocess
from pathlib import Path

import pytest
from layout_comparison_revision import before_layout_comparison
from field_reading_revision import before_field_reading

from prose_preservation import (
    STORE_LAYOUT_AKELLA,
    before_store_layout_akella,
    store_layout_akella_receipt,
)

ROOT = Path(__file__).resolve().parents[1]


def test_distance_study_is_an_exact_addition_to_the_published_guide():
    path = STORE_LAYOUT_AKELLA
    receipt = store_layout_akella_receipt(ROOT)
    prior_copy = before_layout_comparison(ROOT, path, (ROOT / path).read_bytes())
    current = before_field_reading(ROOT, path, prior_copy)
    original = subprocess.check_output(
        ['git', 'show', f"{receipt['base']}:{path}"], cwd=ROOT
    )
    assert before_store_layout_akella(ROOT, path, current) == original
    with pytest.raises(AssertionError):
        before_store_layout_akella(ROOT, path, current + b'\n')


def test_distance_study_distinguishes_prediction_from_store_results():
    text = (ROOT / STORE_LAYOUT_AKELLA).read_text()
    section = text.split('### Akellaほか（2026）', 1)[1].split('\n### ', 1)[0]
    for phrase in (
        '64店舗の図面と52週分の売上',
        '部門の位置を変えていない',
        '距離以外を通じて売上に影響しないという仮定',
        '目標距離との差の絶対値を合計',
        '平均+4.08%（−0.67%〜+9.50%）',
        '平均+3.20%（+0.82%〜+8.5%）',
        '増加率は約3.99%',
        '有効回答は199件',
        '距離だけを変えた比較ではない',
        '実店舗での売上や粗利を測っていない',
    ):
        assert phrase in section
    assert text.count('10.1177/00222429261419762') == 2
