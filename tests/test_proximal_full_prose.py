"""Lock the Proximal wording to its numerical evidence and renderer scope."""
import ast
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

import pytest
import yaml

from prose_preservation import before_proximal_full_prose, before_radfl_full_prose, proximal_full_prose_hash
from paper_result_overviews import before_paper_result_overview


ROOT = Path(__file__).resolve().parents[1]
SLUG = 'proximal-residual-value-inventory-placement'
PAPERS = f'papers/{SLUG}'


def test_exact_reversible_prose_and_no_other_renderer_changes():
    rows = json.loads((ROOT / 'tests/proximal_full_prose_hashes.json').read_bytes())['files']
    shared = 'paper_lab/inventory02.py'
    assert set(rows) == {shared, *(f'{PAPERS}/{n}' for n in
                         ('README.md', 'lab.yaml', 'method.md', 'mapping.md', 'results.json', 'run.py'))}
    for path, row in rows.items():
        last = before_paper_result_overview(ROOT, path, (ROOT / path).read_bytes())
        current = before_radfl_full_prose(ROOT, path, last)
        before = before_proximal_full_prose(ROOT, path, current)
        assert hashlib.sha256(before).hexdigest() == row['before']['sha256']
        for key, digest in (
            ('sha256', hashlib.sha256(current).hexdigest()),
            ('blob', hashlib.sha1(f'blob {len(current)}\0'.encode() + current).hexdigest()),
        ):
            assert proximal_full_prose_hash(ROOT, path, row['before'][key], key) == digest
            with pytest.raises(AssertionError):
                proximal_full_prose_hash(ROOT, path, row['after'][key], key)
        with pytest.raises(AssertionError):
            before_proximal_full_prose(ROOT, path, current + b'\n')
    current = before_radfl_full_prose(ROOT, shared, (ROOT / shared).read_bytes())
    before = before_proximal_full_prose(ROOT, shared, current)
    def leave_other_functions(raw):
        pre, rest = raw.split(b'def proximal(r):',1)
        return pre, rest.split(b'def radfl(r):',1)[1]
    assert leave_other_functions(current) == leave_other_functions(before)


def test_numerical_and_source_boundaries():
    path = f'{PAPERS}/lab.yaml'
    current = (ROOT / path).read_bytes()
    historical = before_paper_result_overview(ROOT, path, current)
    old = yaml.safe_load(before_proximal_full_prose(ROOT, path, historical))
    assert old['sections']['overview'] == yaml.safe_load(historical)['sections']['overview']
    new = yaml.safe_load(current)
    overview = new['sections']['overview']
    assert overview != old['sections']['overview']
    assert overview in (ROOT / PAPERS / 'README.md').read_text()
    assert [x['formula'] for x in old['teaching_figures'][0]['steps']] == [
        x['formula'] for x in new['teaching_figures'][0]['steps']]
    path = f'{PAPERS}/results.json'
    current = (ROOT / path).read_bytes()
    old, new = (json.loads(t) for t in (before_proximal_full_prose(ROOT, path, current),current))
    for record in (old,new):
        del record['note']
        for experiment in record['experiments']:
            del experiment['name']
            experiment['metrics'] = list(experiment['metrics'].values())
    assert old == new
    path = f'{PAPERS}/run.py'
    current = (ROOT / path).read_bytes()
    def algorithms(src):
        tree = ast.parse(src)
        return [ast.dump(f) for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in {'allocate','path'}]
    assert algorithms(before_proximal_full_prose(ROOT,path,current)) == algorithms(current)


def test_signed_hessian_example_does_not_require_nonnegative_inverse():
    examples = (
        (((2,1),(1,2)), (F(1,3), F(1,3))),
        (((2,3),(3,5)), (F(2),F(-1))),
    )
    for ((a,b),(c,d)), expected in examples:
        det = a*d-b*c
        inverse = ((F(d,det),F(-b,det)),(F(-c,det),F(a,det)))
        assert inverse[0][1] < 0 and inverse[1][0] < 0
        assert tuple(map(sum,inverse)) == expected
        assert F(1,a) > 0 and F(1,d) > 0


def test_historical_analog_cost_is_not_split_allocation_or_residual_only():
    from proximal_cost_comparators import PATHS, before_proximal_cost_comparators
    for path in PATHS:
        raw = (ROOT / path).read_bytes()
        assert before_proximal_cost_comparators(ROOT, path, raw) != raw
        with pytest.raises(AssertionError):
            before_proximal_cost_comparators(ROOT, path, raw + b'\n')
    page = yaml.safe_load((ROOT / PAPERS / 'lab.yaml').read_bytes())
    assert '補助項を含めた方式' in page['summary']
    overview = page['sections']['overview']
    paragraphs = overview.split('\n\n')
    assert '500回' in paragraphs[1] and all(v in paragraphs[1] for v in ('0.201%', '12.716%'))
    assert all(v in paragraphs[2] for v in ('分割の試験とは別', '需要を満たした数量あたり',
                                             '0.950', '5.0%', '1.070', '補助項だけを外す'))
    assert '学習と実行で配置後の在庫を評価する考え方は共通' in (ROOT / PAPERS / 'method.md').read_text()
    mapping = (ROOT / PAPERS / 'mapping.md').read_text()
    assert '| §6.1–6.2、表1 |' in mapping and '| §6.3、図4、式(11) |' in mapping
