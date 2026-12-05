"""Exact reversible sources and the SabreAgent-specific teaching claims."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest
import yaml
from paper_result_overviews import before_paper_result_overview

from prose_preservation import before_or_transformer_all_full_prose, before_sabreagent_full_prose, sabreagent_full_prose_hash


ROOT = Path(__file__).resolve().parents[1]
SLUG = 'sabreagent-design-time-inventory'
SOURCE = ROOT / 'papers' / SLUG


def test_exact_prior_kept_for_all_readable_sources():
    records = json.loads((ROOT / 'tests/sabreagent_full_prose_hashes.json').read_text())['files']
    assert set(records) == {'paper_lab/batch29.py', *(f'papers/{SLUG}/{n}' for n in
                            ('lab.yaml', 'README.md', 'method.md', 'mapping.md', 'run.py', 'results.json'))}
    for path, record in records.items():
        current = before_paper_result_overview(ROOT, path, (ROOT / path).read_bytes())
        current = before_or_transformer_all_full_prose(ROOT, path, current)
        prior = before_sabreagent_full_prose(ROOT, path, current)
        from sabreagent_author_method_revision import before_method
        reviewed = before_method(ROOT, path, current)
        for format, value in (
            ('sha256', hashlib.sha256(reviewed).hexdigest()),
            ('blob', hashlib.sha1(f'blob {len(reviewed)}\0'.encode() + reviewed).hexdigest()),
        ):
            assert sabreagent_full_prose_hash(ROOT, path, record['before'][format], format) == value
            with pytest.raises(AssertionError):
                sabreagent_full_prose_hash(ROOT, path, record['after'][format], format)
        assert hashlib.sha256(prior).hexdigest() == record['before']['sha256']
        with pytest.raises(AssertionError):
            before_sabreagent_full_prose(ROOT, path, current + b'\n')


def test_signed_shortage_and_real_order_are_different_quantities():
    spec = importlib.util.spec_from_file_location('sabreagent_standalone', SOURCE / 'run.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    initial, arrivals, demand, target = 0, [0, 8], [5, 2], 3
    stock, lost, _ = module.project(initial, arrivals, demand)
    signed = sum(demand) + target - initial - sum(arrivals), target - stock
    assert (*signed, lost) == (2, -3, 5)
    assert signed[0] - signed[1] == lost
    assert max(0, signed[0]) - max(0, signed[1]) == 2 < lost
    raw = (SOURCE / 'results.json').read_bytes()
    old = json.loads(before_sabreagent_full_prose(ROOT, f'papers/{SLUG}/results.json', raw))
    new = json.loads(raw)
    for q in (old, new):
        del q['note']
        for frame in q['frames']:
            del frame['label']
    assert old == new


def test_sabre_copy_does_not_claim_untouched_test_or_cost_reduction():
    sections = yaml.safe_load((SOURCE / 'lab.yaml').read_bytes())['sections']
    assert '係数そのものは検証データで当てはめました' in sections['evidence']
    assert '4つの集計診断' in sections['evidence']
    assert '開発がテストから完全に独立していたわけではありません' in sections['evidence']
    assert '費用の相対的な削減率ではありません' in sections['evidence']
    assert '次の期は実行しません' in sections['executable_understanding']


def test_shared_renderer_changes_are_confined_to_sabreagent():
    path = 'paper_lab/batch29.py'
    data = before_or_transformer_all_full_prose(ROOT,path,(ROOT / path).read_bytes())
    prior = before_sabreagent_full_prose(ROOT, path, data)
    # The two other branches and the plotting helper are exactly the old source.
    for code in (data, prior):
        assert code.count(b"        elif kind=='or':") == 1
        assert code.count(b'        frames.append(content)') == 1
    before_start = b"        elif kind=='or':"
    before_end = b'        frames.append(content)'
    assert data.split(before_start,1)[1].split(before_end,1)[0] == prior.split(before_start,1)[1].split(before_end,1)[0]
    assert data.split(b'def widget',1)[0] == prior.split(b'def widget',1)[0]


def test_sabre_mapping_distinguishes_orders_from_shortfalls_and_benchmark():
    mapping = (SOURCE / 'mapping.md').read_text()
    assert 'https://arxiv.org/pdf/2609.19760v2' in mapping
    for loc, phrases in {
        'Fig. 1・2、§3': ['言語モデルを呼ばず', '季節性を統計予測に組み合わせる処理を実行していません'],
        '式(1)、式(8)、命題8': ['不足量の差が売り逃した数量に一致', '発注量どうしの差は売り逃した数量と一致するとは限りません'],
        '定理1、付録B': ['需要分布が変わらない3期の人工例', '定理の一般的な証明'],
        '式(4)': ['係数を固定して計算', '係数 `θ` と `c` を選ぶ処理は実行していません'],
        'Table 1、Fig. 4、Table 2、§4.1': ['テスト事例の集計', 'LabはInventoryBenchを再実行していません'],
    }.items():
        row, = (line for line in mapping.splitlines() if line.startswith(f'| {loc} |'))
        assert all(phrase in row for phrase in phrases)
    assert '著者のコードの掲載先を確認できませんでした。公開コードがないという意味ではありません' in mapping
