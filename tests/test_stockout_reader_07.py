from pathlib import Path
import subprocess

import pytest
import yaml

from paper_result_overviews import ids, paper_result_overview_hash, PATHS, records
from stockout_reader_07 import before_stockout_reader_07, stockout_reader_07_hash, stockout_reader_07_receipt

ROOT = Path(__file__).resolve().parents[1]
BASE = '76eac61e272ac936e50edc98938542ee2c2d356c'
P = 'papers/stockout-substitution-likelihood/'


def test_stockout_full_text_preserves_exact_ancestry_and_numeric_fixture():
    receipt = stockout_reader_07_receipt(ROOT)
    assert set(receipt) == {P + n for n in ('README.md','method.md','mapping.md','lab.yaml')}
    for path, row in receipt.items():
        raw = (ROOT/path).read_bytes()
        assert ids(raw) == row['after']
        prior = before_stockout_reader_07(ROOT,path,raw)
        assert prior == subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
        assert ids(prior) == row['before']
        with pytest.raises(AssertionError):
            before_stockout_reader_07(ROOT,path,raw+b'\n')
        for a in ('blob','sha256'):
            assert stockout_reader_07_hash(ROOT,path,row['before'][a],a) == row['after'][a]
            start = records(ROOT)[path]['before'][a] if path in PATHS else row['before'][a]
            assert paper_result_overview_hash(ROOT,path,start,a) == row['after'][a]
            with pytest.raises(AssertionError):
                stockout_reader_07_hash(ROOT,path,row['after'][a],a)
    path=P+'lab.yaml'
    raw=(ROOT/path).read_bytes()
    old,new=map(yaml.safe_load,(before_stockout_reader_07(ROOT,path,raw),raw))
    assert old.keys()==new.keys()
    assert all(old[k]==new[k] for k in old if k not in ('question','summary','core_idea','sections','interactives','teaching_figures'))
    assert old['sections'].keys()==new['sections'].keys()
    for a,b in zip(old['teaching_figures'],new['teaching_figures'],strict=True):
        assert all(a[k]==b[k] for k in ('id','kind','after','source','locator'))
    assert old['teaching_figures'][0]['rows']==new['teaching_figures'][0]['rows']
    overview=new['sections']['overview']
    assert all(v not in overview for v in ('架空例','Lab','画面'))
    assert all(v in overview for v in ('0.5686','0.0860','0.0279','0.2577','0.2210'))
    for name in ('run.py','results.json'):
        assert (ROOT/(P+name)).read_bytes()==subprocess.check_output(['git','show',BASE+':'+P+name],cwd=ROOT)
