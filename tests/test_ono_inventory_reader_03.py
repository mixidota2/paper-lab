from pathlib import Path
import pytest
import yaml

from ono_inventory_reader_03 import (
    before_ono_inventory_reader_03, ono_inventory_reader_03_hash,
    ono_inventory_reader_03_receipt,
)
from paper_result_overviews import PATHS, ids, paper_result_overview_hash

ROOT = Path(__file__).resolve().parents[1]
P = 'papers/ono-inventory-forecast-selection/'


def test_exact_files_and_paper_only_overview():
    receipt = ono_inventory_reader_03_receipt(ROOT)
    assert set(receipt) == {P + k for k in ('README.md', 'method.md', 'mapping.md', 'lab.yaml')}
    for path, row in receipt.items():
        raw = (ROOT/path).read_bytes()
        assert ids(raw) == row['after']
        assert ids(before_ono_inventory_reader_03(ROOT, path, raw)) == row['before']
        with pytest.raises(AssertionError):
            before_ono_inventory_reader_03(ROOT, path, raw + b'\n')
        for alg in ('blob', 'sha256'):
            assert ono_inventory_reader_03_hash(ROOT, path, row['before'][alg], alg) == row['after'][alg]
            if path.endswith(('method.md', 'mapping.md')):
                assert path not in PATHS
                assert paper_result_overview_hash(ROOT, path, row['before'][alg], alg) == row['after'][alg]
                with pytest.raises(AssertionError):
                    paper_result_overview_hash(ROOT, path, row['after'][alg], alg)
    path = P + 'lab.yaml'
    raw = (ROOT/path).read_bytes()
    old, new = map(yaml.safe_load, [before_ono_inventory_reader_03(ROOT, path, raw), raw])
    assert all(old[k] == new[k] for k in old if k not in ('question', 'summary', 'core_idea', 'sections', 'teaching_figures'))
    for field in ('method', 'mapping'):
        assert new['sections'][field] == old['sections'][field]
    for a, b in zip(old['teaching_figures'], new['teaching_figures'], strict=True):
        assert all(a[k] == b[k] for k in ('id', 'kind', 'after', 'source', 'locator'))
    assert [x['formula'] for x in old['teaching_figures'][1]['steps']] == [x['formula'] for x in new['teaching_figures'][1]['steps']]
    overview = new['sections']['overview']
    assert all(x not in overview for x in ('Lab', '画面', '架空'))
    assert all(x in overview for x in ('85,056', '85,093', '401', '720ケース', '1.74%', '0.54%'))
    for name, sha in (
        ('run.py', '30c9123e67a81d484d662555afa4443c9930c03e'),
        ('results.json', '6cdb827182055d26ddc516b7cc0be7b532fe9605'),
    ):
        assert ids((ROOT/(P+name)).read_bytes())['blob'] == sha
