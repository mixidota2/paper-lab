"""Protect ORPR calculations and the other labs using the shared renderer."""
import ast
from pathlib import Path
import json
import subprocess

import pytest
import yaml
from orpr_reader_download_revision import before_orpr_download
from paper_result_overviews import before_paper_result_overview
from prose_preservation import before_orpr_full_prose, before_proximal_full_prose, before_radfl_full_prose, orpr_full_prose_hash

ROOT = Path(__file__).resolve().parents[1]
BASE = 'c2e4172a0f3e7ab083dcfee9be7619575074a0dd'
PREFIX = 'papers/orpr-or-guided-pretrain-reinforce-inventory'


def historical(path):
    return subprocess.check_output(['git','show',f'{BASE}:{path}'],cwd=ROOT)


def test_exact_archive_and_orpr_only_shared_copy():
    paths = {f'{PREFIX}/{name}' for name in ('README.md','lab.yaml','mapping.md','method.md','results.json','run.py')}
    shared = 'paper_lab/inventory02.py'
    rows = json.loads((ROOT/'tests/orpr_full_prose_hashes.json').read_text())['files']
    assert rows.keys() == paths | {shared}
    for path,row in rows.items():
        current = before_radfl_full_prose(ROOT, path, before_paper_result_overview(ROOT,path,(ROOT/path).read_bytes()))
        new = before_proximal_full_prose(ROOT, path, current)
        new = before_orpr_download(ROOT,path,new)
        assert new != historical(path)
        assert before_orpr_full_prose(ROOT,path,new)==historical(path)
        with pytest.raises(AssertionError):
            before_orpr_full_prose(ROOT,path,new+b'\n')
        for alg in ('sha256','blob'):
            assert orpr_full_prose_hash(ROOT,path,row['before'][alg],alg)==row['after'][alg]
            with pytest.raises(AssertionError):
                orpr_full_prose_hash(ROOT,path,row['after'][alg],alg)
    def excluded(raw):
        head,tail = raw.split(b'def orpr(r):',1)
        return head,tail.split(b'\ndef proximal(r):',1)[1]
    current = before_radfl_full_prose(ROOT, shared, (ROOT/shared).read_bytes())
    assert excluded(before_proximal_full_prose(ROOT, shared, current)) == excluded(historical(shared))


def test_orpr_math_data_and_canonical_overview_did_not_change():
    p=f'{PREFIX}/lab.yaml'
    a,b=map(yaml.safe_load,(historical(p),(ROOT/p).read_bytes()))
    prior = yaml.safe_load(before_paper_result_overview(ROOT, p, (ROOT/p).read_bytes()))
    overview = b['sections']['overview']
    assert a['sections']['overview'] == prior['sections'].pop('overview')
    b['sections'].pop('overview')
    assert b['sections'].pop('executable_understanding') != prior['sections'].pop('executable_understanding')
    for key in ('checked', 'scope', 'review_url', 'review_version'):
        assert key not in prior['source_review']
        b['source_review'].pop(key)
    assert b == prior
    readme = (ROOT/PREFIX/'README.md').read_text()
    assert readme.split('## 論文の概要\n\n',1)[1].split('\n\n## 補充量',1)[0] == overview
    for term in ('カテゴリごと', '手本との差', '5,319商品', '9.68%', '3,000',
                 '331商品', '無作為には振り分けず', '売り逃しの損失を測っていません'):
        assert term in overview
    assert (a['sections'].keys() - {'overview','executable_understanding'}) == b['sections'].keys()
    for fig,new in zip(a['teaching_figures'],b['teaching_figures'],strict=True):
        assert all(fig[k]==new[k] for k in ('id','kind','after','source'))
        assert [s['formula'] for s in fig.get('steps',())]==[s['formula'] for s in new.get('steps',())]
    p=f'{PREFIX}/results.json'
    x,y=map(json.loads,(historical(p),(ROOT/p).read_bytes()))
    assert x.pop('note') != y.pop('note')
    for r in (x,y):
        r['experiments'][0].pop('name')
    assert x==y
    p=f'{PREFIX}/run.py'
    def numeric_logic(raw):
        tree=ast.parse(raw)
        for n in ast.walk(tree):
            if isinstance(n,(ast.Module,ast.FunctionDef)) and ast.get_docstring(n):
                n.body=n.body[1:]
            if isinstance(n,ast.keyword) and n.arg in ('note','name'):
                n.value=ast.Constant(None)
        return ast.dump(tree)
    assert numeric_logic(historical(p))==numeric_logic((ROOT/p).read_bytes())
