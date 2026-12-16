"""Keep the exact approved prose revision and the study denominators."""
import hashlib
import itertools
import json
import subprocess
from pathlib import Path

import pytest
import yaml

from prose_preservation import (
    accuracy_full_rewrite_hash, accuracy_rank_reading_hash, before_accuracy_rank_reading,
    restored_before_paper_overview, before_accuracy_metric_definition, accuracy_metric_definition_hash,
    before_accuracy_service_scope, accuracy_service_scope_hash,
)

from paper_result_overviews import before_paper_result_overview
from accuracy_reader_19 import before_accuracy_reader_19

ROOT = Path(__file__).resolve().parents[1]
NAME = 'accuracy-not-service-intermittent-demand'
FILES = json.loads((ROOT / 'tests/accuracy_full_rewrite_hashes.json').read_text())['files']


def archived(path):
    return before_accuracy_reader_19(ROOT, path, (ROOT / path).read_bytes())


@pytest.mark.parametrize('path, algorithm', tuple(itertools.product(FILES, ('blob', 'sha256'))))
def test_accuracy_source_guards_match_exact_reviewed_bytes(path, algorithm):
    row = FILES[path]
    expected = accuracy_full_rewrite_hash(ROOT, path, row['before_' + algorithm], algorithm)
    live = before_paper_result_overview(ROOT, path, (ROOT / path).read_bytes())
    previous = before_accuracy_metric_definition(ROOT, path, live)
    prior = before_accuracy_rank_reading(ROOT, path, previous)
    b = restored_before_paper_overview(ROOT, path, prior)
    actual = (hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()
              if algorithm == 'blob' else hashlib.sha256(b).hexdigest())
    assert expected == actual == row['after_' + algorithm]
    for rejected in (row['after_' + algorithm], '0' * len(actual)):
        with pytest.raises(AssertionError):
            accuracy_full_rewrite_hash(ROOT, path, rejected, algorithm)
    assert accuracy_full_rewrite_hash(ROOT, 'outside/' + path, expected, algorithm) == expected


def test_accuracy_distinguishes_benchmark_counts_and_actual_service():
    data = yaml.safe_load(archived(f'papers/{NAME}/lab.yaml'))
    p = data['sections']['problem']
    e = data['sections']['evidence']
    assert all(s in p for s in ('4,021品目','3,828品目','20,330件','4,558品目'))
    assert '補充規則の目標90%' in e and '| 77.5% | 92.0% |' in e
    assert '注文完納率の54%から63%' in e and '80%以上で完納率80%以上' in e
    assert '−0.555264' in data['sections']['results'] and 'NOT OBSERVED' in data['sections']['results']


def test_accuracy_rank_text_and_source_labels_change_without_experiment_changes():
    slug_path = 'papers/' + NAME + '/'
    path = slug_path + 'lab.yaml'
    after_raw = before_accuracy_metric_definition(ROOT, path, before_accuracy_service_scope(ROOT, path, archived(path)))
    before_raw = before_accuracy_rank_reading(ROOT, path, after_raw)
    after, before = map(yaml.safe_load, (after_raw, before_raw))
    revised_summary = after.pop('summary')
    before.pop('summary')
    readme_path = slug_path + 'README.md'
    assert revised_summary in before_accuracy_metric_definition(ROOT, readme_path, before_accuracy_service_scope(ROOT, readme_path, archived(readme_path))).decode()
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
        raw = before_accuracy_metric_definition(ROOT, name, before_accuracy_service_scope(ROOT, name, archived(name)))
        previous = before_accuracy_rank_reading(ROOT, name, raw)
        expected = hashlib.sha256(previous).hexdigest()
        assert accuracy_rank_reading_hash(ROOT, name, expected) == hashlib.sha256(raw).hexdigest()
        with pytest.raises(AssertionError):
            before_accuracy_rank_reading(ROOT, name, raw+b'\n')



def test_accuracy_metric_definitions_distinguish_order_and_material_outcomes():
    old = lambda filename: archived(f'papers/{NAME}/{filename}').decode()
    data = yaml.safe_load(old('lab.yaml'))
    sections = data['sections']
    assert data['summary'] in old('README.md')
    assert '実際の補充方法は変えていません' in sections['overview']
    assert all(k in sections['evidence'] for k in (
        '例示の目標', '補正後のChronos-2も届きません',
        '注文完納率の54%から63%', '品目別の代理指標の77.5%から92.0%',
    ))
    assert '契約基準' not in sections['evidence']
    for prose in (sections['problem'], old('method.md')):
        assert '需要が一度もなかった組み合わせは1' in prose
        assert '各組み合わせを同じ重みで平均' in prose


@pytest.mark.parametrize('filename', ('lab.yaml', 'README.md', 'method.md'))
@pytest.mark.parametrize('algorithm', ('sha256', 'blob'))
def test_accuracy_metric_definition_receipt_rejects_unreviewed_bytes(filename, algorithm):
    path = 'papers/' + NAME + '/' + filename
    raw = before_accuracy_service_scope(ROOT, path, archived(path))
    before = before_accuracy_metric_definition(ROOT, path, raw)

    def digest(content):
        if algorithm == 'blob':
            return hashlib.sha1(f'blob {len(content)}\0'.encode() + content).hexdigest()
        return hashlib.sha256(content).hexdigest()

    assert accuracy_metric_definition_hash(ROOT, path, digest(before), algorithm) == digest(raw)
    with pytest.raises(AssertionError):
        before_accuracy_metric_definition(ROOT, path, raw + b'\n')
    with pytest.raises(AssertionError):
        accuracy_metric_definition_hash(ROOT, path, digest(raw), algorithm)


def test_mapping_keeps_author_benchmark_and_artificial_replay_separate(tmp_path):
    from paper_lab.build import build

    path = f'papers/{NAME}/mapping.md'
    raw = (ROOT / path).read_bytes()
    assert before_paper_result_overview(ROOT, path, raw) != raw
    _, paper, lab, _ = archived(path).decode().split('\n## ')
    assert all(token in paper for token in ('80%', '−0.555', '−0.278', '54%から63%',
                                             '77.5%から92.0%', '期間中に需要がなかった場合は100%'))
    assert all(token in lab for token in ('−0.555264', '144件', '2期間', '47.9%から97.9%',
                                            'Labの平均絶対誤差とは異なります', '同じ平均と標準偏差'))
    assert '47.9%' not in paper and '144件' not in paper
    build(ROOT, site_dir=tmp_path)
    assert (tmp_path/'downloads'/NAME/'mapping.md').read_bytes() == raw
    live_paper, live_lab = raw.decode().split('## Labの検証', 1)
    assert '47.9%' not in live_paper and '144件' not in live_paper
    assert 'この計算に非公開の実注文は使っておらず' in (tmp_path/'papers'/f'{NAME}.html').read_text()
    assert '−0.555264' in live_lab and '144件' in live_lab
    assert '表Vで測ったのは別の指標' in live_paper



@pytest.mark.parametrize('filename', ('lab.yaml', 'README.md', 'method.md', 'mapping.md'))
def test_accuracy_service_scope_receipt_rejects_unreviewed_bytes(filename):
    path = f'papers/{NAME}/{filename}'
    raw = archived(path)
    prior = before_accuracy_service_scope(ROOT, path, raw)
    assert prior == subprocess.check_output(['git', 'show', f'8f976c7289fcaaa85e0accf8e39f11105100907a:{path}'], cwd=ROOT)
    for algorithm, digest in (
        ('sha256', lambda b: hashlib.sha256(b).hexdigest()),
        ('blob', lambda b: hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()),
    ):
        assert accuracy_service_scope_hash(ROOT, path, digest(prior), algorithm) == digest(raw)
        with pytest.raises(AssertionError):
            accuracy_service_scope_hash(ROOT, path, digest(raw), algorithm)
    with pytest.raises(AssertionError):
        before_accuracy_service_scope(ROOT, path, raw + b'\n')
