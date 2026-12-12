import json
from pathlib import Path

import pytest
import yaml

from prose_preservation import (
    before_netflix_counterfactual_full_prose,
    before_netflix_counterfactual_overview,
    before_netflix_propensity_example,
    netflix_counterfactual_overview_hash,
)

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'papers/netflix-counterfactual-observability/'


def read_pair(name):
    path = PREFIX + name
    current = (ROOT / path).read_bytes()
    return before_netflix_counterfactual_full_prose(ROOT, path, current), current


def test_netflix_counterfactual_prose_holds_numeric_experiment_fixed():
    old, current = map(json.loads, read_pair('results.json'))
    assert current['experiments'][0]['n'] == 120000
    assert current['experiments'][0]['metrics']['incrementality'] == 0.04270420274730685
    for value in (old, current):
        del value['note']
        for e in value['experiments']:
            del e['name']
    assert old == current


def test_netflix_counterfactual_overview_is_paper_result():
    path = PREFIX + 'lab.yaml'
    original, current = read_pair('lab.yaml')
    latest = before_netflix_propensity_example(ROOT, path, current)
    previous = before_netflix_counterfactual_overview(ROOT, path, latest)
    assert yaml.safe_load(original)['sections']['overview'] == yaml.safe_load(previous)['sections']['overview']
    before, after = map(yaml.safe_load, (previous, latest))
    old_overview = before['sections'].pop('overview')
    new_overview = after['sections'].pop('overview')
    assert new_overview != old_overview
    assert before == after
    receipt = json.loads((ROOT / 'tests/netflix_counterfactual_overview_receipt.json').read_text())
    assert all(netflix_counterfactual_overview_hash(ROOT, path, receipt['before'][a], a) == receipt['after'][a]
               for a in ('sha256', 'blob'))
    with pytest.raises(AssertionError):
        before_netflix_counterfactual_overview(ROOT, path, latest + b'\n')
    assert all(s in new_overview for s in ('ホーム画面の推薦枠', '11件', '0.8212', '個々の作品', '正例ラベル'))
    lead = read_pair('README.md')[1].decode().split('\n\n')[1]
    assert all(phrase in lead for phrase in ('11件のA/Bテスト', '0.8212', '新しい推薦枠でも同じ精度になるとは限りません'))
    assert '人工' not in lead
    assert '120000' not in new_overview
