import json
import hashlib
from pathlib import Path

import pytest
import yaml

from catalog_summary_revision import before_catalog_summary
from paper_result_overviews import before_paper_result_overview
from prose_preservation import before_diff_projection_full_prose, diff_projection_source_version_hash

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'papers/diff-projection-feasible-multi-echelon-inventory'


def test_receipt_matches_only_exact_versioned_files():
    rows = json.loads((ROOT / 'tests/diff_projection_source_version_hashes.json').read_text())['files']
    assert set(rows) == {(DOCS / n).relative_to(ROOT).as_posix() for n in ('lab.yaml', 'README.md', 'mapping.md')}
    for path, row in rows.items():
        data = before_diff_projection_full_prose(ROOT, path, before_catalog_summary(ROOT, path, before_paper_result_overview(ROOT, path, (ROOT / path).read_bytes())))
        for algo, digest in [
            ('sha256', hashlib.sha256(data).hexdigest()),
            ('blob', hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()),
        ]:
            assert row['after_' + algo] == digest
            assert diff_projection_source_version_hash(ROOT, path, row['before_' + algo], algo) == digest
            with pytest.raises(AssertionError):
                diff_projection_source_version_hash(ROOT, path, digest, algo)


def test_readable_comparison_keeps_the_original_proof_version():
    lab = yaml.safe_load((DOCS / 'lab.yaml').read_text())
    readme = (DOCS / 'README.md').read_text()
    assert lab['urls']['paper'].endswith('2608.02343')
    assert lab['urls']['pdf'].endswith('2608.02343v1')
    assert lab['source_review']['url'].endswith('2608.02343v1')
    assert all(fig['source'].endswith('2608.02343v1') for fig in lab['teaching_figures'])
    assert '2608.02343v1)' in (DOCS / 'mapping.md').read_text()
    ov, ev = (lab['sections'][k] for k in ('overview', 'evidence'))
    assert ov in readme and ev in readme
    assert all(v in ov for v in ('改訂版', '基本設定で0.9%', '1.8%', '実際の工場で生産計画を変えた結果ではありません'))
    new, legacy = ev.split('以下は[初版の一次資料PDF（v1）]')
    assert all(v in new for v in ('2608.02343v2#S6.SS4', '1,000通り', '99%'))
    assert all(v in legacy for v in ('2608.02343v1)', '0.91%', '22/24', '3.22%／2.54%'))
    assert '3.1%' not in ov
    asml_main, separate_and_ablations = new.split('表5の4設定とは別に', 1)
    assert '3.1%' not in asml_main
    extra, ablation = separate_and_ablations.split('改訂版の表6では', 1)
    assert all(fragment in extra for fragment in ('k−−', '3.1%', '主要4設定の数字ではありません'))
    assert all(fragment in ablation for fragment in ('11.9±2.0%', '35.9±6.9%', '射影の勾配までSTE', '評価時には同じ整数化'))
    path = (DOCS / 'lab.yaml').relative_to(ROOT).as_posix()
    reviewed = before_catalog_summary(ROOT, path, before_paper_result_overview(ROOT, path, (ROOT / path).read_bytes()))
    old_lab = yaml.safe_load(before_diff_projection_full_prose(ROOT, path, reviewed))
    prior = yaml.safe_load(before_paper_result_overview(ROOT, path, (ROOT/path).read_bytes()))
    assert prior['sections'].pop('overview') == old_lab['sections']['overview']
    lab['sections'].pop('overview')
    assert lab == prior
    assert all(v in ov for v in ('表5の4設定すべて', '211.4から204.2', '66.6から71.2',
                                  '上がりました', '平均総費用'))

def test_mapping_keeps_v1_explanations_separate_from_v2_results():
    mapping = (DOCS / 'mapping.md').read_text()
    for loc, phrases in {
        'v1 補題1・系1': ['中心差分', '上限を動かしたときの勾配を確かめていません'],
        'v1 §4.1.2': ['上限を守り', '目的値も悪化しない場合', '（HDPO）', '整数化の部分だけ', '（STE）も実行していません'],
        'v1 定義1、図5': ['両製品を1個ずつ', '面積や体積', '一般的な証明'],
        'v1 表1・2・4・5': ['表4の設定1', '費用を再計算していません'],
        'v2 表5・6、§6.4〜6.5': ['シミュレーションした表5', '比べた表6', '信頼区間の計算'],
    }.items():
        row, = (line for line in mapping.splitlines() if line.startswith(f'| {loc} |'))
        assert all(phrase in row for phrase in phrases)
