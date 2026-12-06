import ast
import json
from pathlib import Path
import subprocess
import sys
import yaml
import pytest
from paper_result_overviews import before_paper_result_overview
from stockout_author_scope import before_summary, summary_hash, ids

from prose_preservation import before_stockout_full_prose

ROOT=Path(__file__).resolve().parents[1]
PREFIX='papers/stockout-data-debt/'

def pair(name):
    path=PREFIX+name
    new=before_paper_result_overview(ROOT,path,(ROOT/path).read_bytes())
    return before_stockout_full_prose(ROOT,path,new),new

def test_the_overview_and_figure_numbers_stay_unchanged():
    a,b=map(yaml.safe_load,pair('lab.yaml'))
    path = PREFIX + 'lab.yaml'
    raw = before_paper_result_overview(ROOT, path, (ROOT / path).read_bytes())
    restored = before_summary(ROOT, path, raw)
    assert a['sections']['overview'] == yaml.safe_load(restored)['sections']['overview']
    overview = b['sections']['overview']
    assert all(x in overview for x in ('同じ30組','27通り','9設定','6設定','18設定','3設定','実店舗で発注を変えた効果は測っていません'))
    assert 'Lab' not in overview
    b['sections']['overview'] = yaml.safe_load(restored)['sections']['overview']
    assert b == yaml.safe_load(restored)
    for algo, digest in ids(restored).items():
        assert summary_hash(ROOT, path, digest, algo) == ids(raw)[algo]
    with pytest.raises(AssertionError):
        before_summary(ROOT, path, raw + b'\n')
    assert a['verification']==b['verification']
    for key in ('id','arxiv_id','urls','topics','figures'):
        assert a[key]==b[key]
    assert a['teaching_figures'][1]['columns']==b['teaching_figures'][1]['columns']
    assert a['teaching_figures'][1]['rows']==b['teaching_figures'][1]['rows']

def test_only_display_text_changes_and_the_replay_stays_exact(tmp_path):
    a,b=map(json.loads,pair('results.json'))
    def strip_display(d):
        del d['note']
        for item in d['experiments']: del item['name']
        e=d['explorer']
        assert e['default']==5
        del e['label'],e['metric']
        for frame in e['frames']:
            del frame['note']
            for bar in frame['bars']: del bar['label']
    for d in (a,b): strip_display(d)
    assert a==b
    assert [f['value'] for f in b['explorer']['frames']]==[1,2,3,5,7,11,21]
    assert b['calculations'][5]['worst_regret']==[.25,.25]
    assert b['carryover']['data_debt']==.1225
    run_before,run_after=pair('run.py')
    def numeric_code(raw):
        tree=ast.parse(raw)
        assert isinstance(tree.body.pop(0),ast.Expr)
        output=next(i for i,n in enumerate(tree.body) if isinstance(n,ast.FunctionDef) and n.name=='results')
        tree.body.pop(output)
        return ast.dump(tree,include_attributes=False)
    assert numeric_code(run_before)==numeric_code(run_after)
    (tmp_path/'run.py').write_bytes(run_after)
    subprocess.run([sys.executable,'-S','run.py'],cwd=tmp_path,check=True)
    assert (tmp_path/'results.json').read_bytes()==pair('results.json')[1]


def test_mapping_distinguishes_fixed_rules_from_author_evaluation():
    raw = (ROOT / PREFIX / 'mapping.md').read_bytes()
    assert before_paper_result_overview(ROOT, PREFIX + 'mapping.md', raw) != raw
    text = raw.decode()
    for item in ('需要が0個となる確率は0.25から0.75',
                 '初日に1個買い、その後は買わないルール',
                 '0.1225', '複数のルールを確率で使い分ける方法',
                 '著者のコードでこれらの実験をやり直していません'):
        assert item in text
