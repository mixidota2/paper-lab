from pathlib import Path
import json
from xml.etree import ElementTree
import pytest
import yaml

from paper_result_overviews import ids
from prose_preservation import reading_prose_hash, quasid_reader_assets_rows
from quasid_reader_04 import before_quasid_reader_04, quasid_reader_04_hash, quasid_reader_04_receipt

ROOT = Path(__file__).resolve().parents[1]
P = 'papers/quasid-collision-qualified-sid/'


def test_exact_files_numerical_conditions_and_only_paper_in_overview():
    receipt = quasid_reader_04_receipt(ROOT)
    assert set(receipt) == {P + n for n in ('README.md', 'method.md', 'mapping.md', 'lab.yaml',
                                            'figures/geometry.svg', 'figures/online.svg')}
    historical = quasid_reader_assets_rows(ROOT)
    early = json.loads((ROOT/'tests/reading_prose_revision_hashes.json').read_bytes())['files']
    overview_receipt = json.loads((ROOT/'tests/paper_overview_hashes.json').read_bytes())['files']
    body = json.loads((ROOT/'tests/quasid_full_rewrite_hashes.json').read_bytes())['files']
    for path, row in receipt.items():
        current = (ROOT/path).read_bytes()
        before = before_quasid_reader_04(ROOT, path, current)
        assert ids(before) == row['before'] and ids(current) == row['after']
        with pytest.raises(AssertionError):
            before_quasid_reader_04(ROOT, path, current + b'\n')
        for alg in ('blob', 'sha256'):
            assert quasid_reader_04_hash(ROOT, path, row['before'][alg], alg) == row['after'][alg]
            assert reading_prose_hash(ROOT, path, early.get(path, overview_receipt.get(path, body[path]))['before_' + alg], alg) == row['after'][alg]
            with pytest.raises(AssertionError):
                quasid_reader_04_hash(ROOT, path, row['after'][alg], alg)
        if path.endswith('.svg'):
            geometry = lambda raw: [(n.tag, n.attrib) for n in ElementTree.fromstring(raw).iter()]
            assert geometry(before) == geometry(current)
    path = P + 'lab.yaml'
    new = yaml.safe_load((ROOT/path).read_bytes())
    old = yaml.safe_load(before_quasid_reader_04(ROOT, path, (ROOT/path).read_bytes()))
    assert all(old[k] == new[k] for k in old if k not in ('question','summary','sections','core_idea','teaching_figures','figures','interactives'))
    assert tuple(new['sections']) == tuple(old['sections'])
    for a, b in zip(old['teaching_figures'], new['teaching_figures'], strict=True):
        assert all(a[k] == b[k] for k in ('id', 'kind', 'after', 'source', 'locator'))
        assert [x['formula'] for x in a.get('steps', [])] == [x['formula'] for x in b.get('steps', [])]
    overview = new['sections']['overview']
    assert all(v in overview for v in ('対照学習','正例','0.0211','0.0230','0.55%','2.38%', '割合を直接測った値ではありません'))
    assert all(v not in overview for v in ('Lab','架空','画面'))
    for name in ('run.py', 'results.json'):
        assert ids((ROOT/(P+name)).read_bytes()) == {alg: historical[P+name]['after_' + alg] for alg in ('blob','sha256')}
