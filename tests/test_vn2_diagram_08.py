from pathlib import Path
import subprocess

import pytest
import yaml

from paper_result_overviews import ids, paper_result_overview_hash, records
from vn2_diagram_08 import before_vn2_diagram_08, vn2_diagram_08_receipt, vn2_diagram_08_hash

ROOT=Path(__file__).resolve().parents[1]
BASE='6a4b073153c2c54e5847210eb7e75a147e80e6f3'
P='papers/vn2-stockout-catboost/'
PATH=P+'lab.yaml'


def test_only_teaching_text_changed_and_exact_history_remains():
    raw=(ROOT/PATH).read_bytes()
    old=before_vn2_diagram_08(ROOT,PATH,raw)
    assert old==subprocess.check_output(['git','show',BASE+':'+PATH],cwd=ROOT)
    row=vn2_diagram_08_receipt(ROOT)[PATH]
    assert ids(raw)==row['after'] and ids(old)==row['before']
    with pytest.raises(AssertionError):
        before_vn2_diagram_08(ROOT,PATH,raw+b'\n')
    for alg in ('sha256','blob'):
        assert vn2_diagram_08_hash(ROOT,PATH,row['before'][alg],alg)==row['after'][alg]
        assert paper_result_overview_hash(ROOT,PATH,records(ROOT)[PATH]['before'][alg],alg)==row['after'][alg]
        with pytest.raises(AssertionError):
            vn2_diagram_08_hash(ROOT,PATH,row['after'][alg],alg)
    before,after=map(yaml.safe_load,(old,raw))
    a,b=before.pop('teaching_figures'),after.pop('teaching_figures')
    assert before==after
    for x,y in zip(a,b,strict=True):
        assert all(x[k]==y[k] for k in ('id','kind','after','locator','source'))
        assert [s['formula'] for s in x.get('steps',[])]==[s['formula'] for s in y.get('steps',[])]
    assert [r['label'] for r in a[1]['rows']]==[r['label'] for r in b[1]['rows']]
    assert [len(r['nodes']) for r in a[1]['rows']]==[len(r['nodes']) for r in b[1]['rows']]
    assert '直近53週に欠品していない週が45週以上' in b[0]['caption']
    assert '注文はt+3週の初めに届きます' in b[1]['caption']
    assert '今週末に発注します' in b[1]['rows'][0]['nodes'][0]['text']
    for name in ('README.md','method.md','run.py','results.json','figures/censoring.svg','figures/masking.svg','figures/order.svg'):
        path=P+name
        assert (ROOT/path).read_bytes()==subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
