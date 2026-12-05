"""The two revised sentences preserve historical readings and links exactly."""

import json
import re
from pathlib import Path
from subprocess import check_output

import pytest

from prose_preservation import reading_prose_hash
from research_notes_reader_revision import (
    README, SHELF, before_batch_index, before_research_questions_link, before_research_notes_reader, identity, research_notes_reader_hash, revisions,
)
from source_overview_corrections import source_overview_correction_hash

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('path', [README, SHELF])
def test_exact_revision_preserves_one_sentence_and_all_references(path):
    rows = revisions(ROOT)
    assert rows.keys() == {README, SHELF}
    row = rows[path]
    current = (ROOT / path).read_bytes()
    if path == README:
        current = before_research_questions_link(ROOT, before_batch_index(ROOT, current))
    elif path == SHELF:
        rewrite = row['full_rewrite']
        assert rewrite['prior'] == row['after']
        for algorithm in ('sha256', 'blob'):
            assert identity(current, algorithm) == rewrite['after'][algorithm]
        current = check_output(['git', 'show', f"{rewrite['prior_commit']}:{SHELF}"], cwd=ROOT)
        assert identity(current, 'sha256') == rewrite['prior']['sha256']
    before = before_research_notes_reader(ROOT, path, current)
    assert before.count(row['old'].encode()) == 1
    assert before.replace(row['old'].encode(), row['new'].encode()) == current
    for pattern in (rb'^#.*$', rb'\[[^\]]+\]\([^)]+\)', rb'<a id="[^"]+">', rb'\d+(?:\.\d+)?', rb'\|'):
        assert re.findall(pattern, before, re.M) == re.findall(pattern, current, re.M)
    with pytest.raises(AssertionError):
        before_research_notes_reader(ROOT, path, current + b'\n')


@pytest.mark.parametrize('path', [README, SHELF])
@pytest.mark.parametrize('algorithm', ['sha256', 'blob'])
def test_historical_layer_also_reaches_the_current_bytes(path, algorithm):
    row = revisions(ROOT)[path]
    current = identity((ROOT / path).read_bytes(), algorithm)
    assert research_notes_reader_hash(ROOT, path, row['before'][algorithm], algorithm) == current
    if path == README:
        historical = json.loads((ROOT / 'tests/source_overview_corrections.json').read_text())['files'][path]
        assert historical['after'][algorithm] == row['before'][algorithm]
        assert source_overview_correction_hash(ROOT, path, historical['before'][algorithm], algorithm) == current
    else:
        historical = json.loads((ROOT / 'tests/reading_prose_revision_hashes.json').read_text())['files'][path]
        assert historical['after_' + algorithm] == row['before'][algorithm]
        assert reading_prose_hash(ROOT, path, historical['before_' + algorithm], algorithm) == current
    for unexpected in (current, '0' * len(current)):
        with pytest.raises(AssertionError):
            research_notes_reader_hash(ROOT, path, unexpected, algorithm)


def test_dated_research_questions_remain_a_verbatim_record():
    record = (ROOT / 'research-data/research-questions-2026-10-08.md').read_bytes()
    assert identity(record, 'sha256') == 'e342854f153ac7bee41dc5dc7af16262b91fba611aa995b0e3c87cc521c40d66'



def test_shelf_comparison_preserves_the_six_groups_of_evidence():
    report = (ROOT / SHELF).read_text()
    cases = re.findall(r'^### (.*)：', report, re.M)
    assert cases == ['Albert Heijn', 'タイヤ', 'Sonae', 'DCMP', 'Chu', 'Sachseほか']
    for evidence in (
        ('37店', '前半16週', '残り4週', '粗利が6.2%'),
        ('47品', '11品', '574店', '5.8%'),
        ('25事例', '8カテゴリ', '400件', '平均48%'),
        ('61店', '59店', '4.40%'),
        ('約25%', '128.7 cm', '121.5 cm', '7.2 cm分が収まりません'),
        ('24店', '0.872倍', 'p<0.10', '42面', '0.85%', '両方の利益は実験後にモデルで計算'),
    ):
        assert all(token in report for token in evidence)
    assert '確認した範囲にはありませんでした' in report
    assert '店全体で棚本数を固定し、カテゴリ間で配り直す' in report
    assert 'カテゴリ内で商品や面数を配り直す' in report
    assert 'これは6事例で足りなかった検証を補う提案' in report
    for target in ('chu-2009-ja.md', 'display-variety-2023-ja.md'):
        assert f']({target})' in report
        assert (ROOT / SHELF).with_name(target).is_file()
    assert 'pp.875〜878と図4を確認しました' in report
    assert '表画像は未確認で、再推定はしていません' in report
