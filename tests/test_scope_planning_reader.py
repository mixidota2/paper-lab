from pathlib import Path

import pytest
import yaml

from paper_result_overviews import ids
from scope_planning_reader import (
    before_scope_planning_reader, scope_planning_reader_hash, scope_planning_receipt,
)

ROOT = Path(__file__).resolve().parents[1]
PAPER = 'papers/scope-coupled-supply-chain-policies'


def test_reader_rewrite_reconstructs_exact_predecessor_and_rejects_altered_bytes():
    receipt = scope_planning_receipt(ROOT)
    assert set(receipt) == {f'{PAPER}/{name}' for name in ('README.md', 'lab.yaml', 'method.md', 'mapping.md')}
    for path, expected in receipt.items():
        new = (ROOT / path).read_bytes()
        assert ids(new) == expected['after']
        assert ids(before_scope_planning_reader(ROOT, path, new)) == expected['before']
        with pytest.raises(AssertionError):
            before_scope_planning_reader(ROOT, path, new + b'\n')
        for algorithm in ('sha256', 'blob'):
            assert scope_planning_reader_hash(ROOT, path, expected['before'][algorithm], algorithm) == expected['after'][algorithm]


def test_summary_only_reports_paper_and_teaching_example_stays_separate():
    readme = (ROOT / PAPER / 'README.md').read_text()
    new = yaml.safe_load((ROOT / PAPER / 'lab.yaml').read_bytes())
    summary = new['sections']['overview']
    assert readme.split('## 概要\n\n')[1].split('\n\n## ')[0] == summary
    assert all(value in summary for value in ('18のシナリオ', '約0.026%', '1.58%', '42.7%', '実現利益や欠品を測ったわけではありません'))
    assert all(value not in summary for value in ('架空', '11.1', '13.3'))
    assert '11.1' in new['sections']['results'] and '13.3' in new['sections']['results']
    assert '道路' in new['sections']['what_we_did_not_verify']
