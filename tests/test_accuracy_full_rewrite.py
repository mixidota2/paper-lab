"""Keep the exact approved prose revision and the study denominators."""
import hashlib
import itertools
import json
from pathlib import Path

import pytest
import yaml

from prose_preservation import (
    accuracy_full_rewrite_hash, accuracy_rank_reading_hash, before_accuracy_rank_reading,
    restored_before_paper_overview,
)

ROOT = Path(__file__).resolve().parents[1]
NAME = 'accuracy-not-service-intermittent-demand'
FILES = json.loads((ROOT / 'tests/accuracy_full_rewrite_hashes.json').read_text())['files']


@pytest.mark.parametrize('path, algorithm', tuple(itertools.product(FILES, ('blob', 'sha256'))))
def test_accuracy_source_guards_match_exact_reviewed_bytes(path, algorithm):
    row = FILES[path]
    expected = accuracy_full_rewrite_hash(ROOT, path, row['before_' + algorithm], algorithm)
    prior = before_accuracy_rank_reading(ROOT, path, (ROOT / path).read_bytes())
    b = restored_before_paper_overview(ROOT, path, prior)
    actual = (hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()
              if algorithm == 'blob' else hashlib.sha256(b).hexdigest())
    assert expected == actual == row['after_' + algorithm]
    for rejected in (row['after_' + algorithm], '0' * len(actual)):
        with pytest.raises(AssertionError):
            accuracy_full_rewrite_hash(ROOT, path, rejected, algorithm)
    assert accuracy_full_rewrite_hash(ROOT, 'outside/' + path, expected, algorithm) == expected


def test_accuracy_distinguishes_benchmark_counts_and_actual_service():
    data = yaml.safe_load((ROOT / 'papers' / NAME / 'lab.yaml').read_text())
    p = data['sections']['problem']
    e = data['sections']['evidence']
    assert all(s in p for s in ('4,021品目','3,828品目','20,330件','4,558品目'))
    assert '補充規則の目標90%' in e and '| 77.5% | 92.0% |' in e
    assert '| 54% | 63% |' in e and '80%以上で完納率80%以上' in e
    assert '−0.555264' in data['sections']['results'] and 'NOT OBSERVED' in data['sections']['results']


def test_accuracy_rank_text_and_source_labels_change_without_experiment_changes():
    slug_path = 'papers/' + NAME + '/'
    path = slug_path + 'lab.yaml'
    after_raw = (ROOT / path).read_bytes()
    before_raw = before_accuracy_rank_reading(ROOT, path, after_raw)
    after, before = map(yaml.safe_load, (after_raw, before_raw))
    revised_summary = after.pop('summary')
    before.pop('summary')
    assert revised_summary in (ROOT / (slug_path + 'README.md')).read_text()
    overview = after['sections'].pop('overview')
    before['sections'].pop('overview')
    assert all(s in overview for s in ('予測誤差（MASE）が小さい順', '注文完納率が高い順',
                                       '−0.555', '−0.278', '4,558品目'))
    evidence = after['sections'].pop('evidence')
    before['sections'].pop('evidence')
    assert '両方とも1位が良い' in evidence and '予測を始める時点までの値だけ' in evidence
    for doc in (after, before):
        figure = next(row for row in doc['teaching_figures'] if row['id'] == 'regimes')
        if doc is after:
            assert '§IV-A本文' in figure['caption'] and '図3' in figure['caption']
        figure.pop('caption')
        figure.pop('locator')
    assert after == before
    for name in ('lab.yaml', 'README.md'):
        name = slug_path + name
        raw = (ROOT / name).read_bytes()
        previous = before_accuracy_rank_reading(ROOT, name, raw)
        expected = hashlib.sha256(previous).hexdigest()
        assert accuracy_rank_reading_hash(ROOT, name, expected) == hashlib.sha256(raw).hexdigest()
        with pytest.raises(AssertionError):
            before_accuracy_rank_reading(ROOT, name, raw+b'\n')
