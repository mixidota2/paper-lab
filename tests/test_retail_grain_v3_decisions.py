from pathlib import Path

import pytest
import yaml

from retail_grain_v3_decisions import BASE, PATHS, before_retail_grain_v3

ROOT = Path(__file__).resolve().parents[1]


def test_v3_forecast_error_is_separate_from_simulated_order_cost():
    current = yaml.safe_load((ROOT / (BASE + 'lab.yaml')).read_text())
    overview = current['sections']['overview']
    readme = (ROOT / (BASE + 'README.md')).read_text()
    evidence = (ROOT / (BASE + 'evidence.md')).read_text()
    assert overview == readme.split('## 論文の概要\n\n', 1)[1].split('\n\n[第3版の論文]', 1)[0]
    assert all(term in overview for term in ('Favoritaを除く8単位のうち3つ', '80%分位点', '9.4%', '0.972', '0.977'))
    assert 'Lab' not in overview and '教材' not in overview
    assert '| 10.1% | 10.0% | 9.4% |' in evidence
    assert '| 20.8% | 18.6% | 18.8% |' in evidence
    assert '| 0.972 | 1.000 | 0.977 |' in evidence
    assert '| 4 | 3 | 1（M5） |' in evidence
    assert '| 3 | 5 | 0 |' in evidence
    for path in PATHS:
        raw = (ROOT / path).read_bytes()
        assert before_retail_grain_v3(ROOT, path, raw) != raw
        with pytest.raises(AssertionError):
            before_retail_grain_v3(ROOT, path, raw + b'\n')
