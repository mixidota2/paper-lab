"""Verify the same-forecast, different fallback and denominator example."""
from fractions import Fraction
from pathlib import Path
import re

import pytest

from joint_price_replenishment import PATH, before_forecast_coverage
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]
ANCHOR = 'id="forecast-coverage-and-fallback"'


def mae(actual, forecast):
    return Fraction(sum(abs(y - f) for y, f in zip(actual, forecast, strict=True)), len(actual))


def test_coverage_and_fallback_change_comparison_scope():
    raw = (ROOT / PATH).read_text()
    section = raw.split(ANCHOR, 1)[1].split('### 基準の発注量を調整してから比べる', 1)[0]
    rows = re.findall(r'\| [A-D] \| (\d+)個 \| (\d+)個 \| (\d+個|値なし) \|', section)
    assert len(rows) == 4
    actual = [int(row[0]) for row in rows]
    current = [int(row[1]) for row in rows]
    cand = [int(row[2][:-1]) if row[2].endswith('個') else None for row in rows]
    subset = [i for i, f in enumerate(cand) if f is not None]
    assert Fraction(len(subset), len(rows)) == Fraction(1, 2) and '50%' in section
    assert mae(actual, current) == Fraction(5, 2) and '2.5個' in section
    assert mae([actual[i] for i in subset], [current[i] for i in subset]) == 1
    assert mae([actual[i] for i in subset], [cand[i] for i in subset]) == 0
    assert mae(actual, [c if c is not None else f for c, f in zip(cand, current, strict=True)]) == 2
    assert mae(actual, [c if c is not None else 0 for c in cand]) == 8
    assert '2.0個' in section and '8.0個' in section
    assert '<table>' in markdown_to_html(section)


def test_forecast_coverage_replay_detects_unreviewed_change():
    raw = (ROOT / PATH).read_bytes()
    assert ANCHOR.encode() not in before_forecast_coverage(ROOT, PATH, raw)
    with pytest.raises(AssertionError):
        before_forecast_coverage(ROOT, PATH, raw.replace('8.0個'.encode(), '6.0個'.encode(), 1))
