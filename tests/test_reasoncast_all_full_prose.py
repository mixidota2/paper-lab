"""Keep the current publication's paper summary and durable input behavior separate."""
import ast
import json
import re
from pathlib import Path
import subprocess
import sys

import pytest
import yaml
from prose_preservation import before_reasoncast_all_full_prose
from paper_result_overviews import before_paper_result_overview

ROOT=Path(__file__).resolve().parents[1]
P='papers/reasoncast-agentic-demand-forecasting/'
W='paper_lab/batch28.py'
FILES={P+n for n in 'README.md interactive.html interactive.js lab.yaml mapping.md method.md model.js results.json run.py'.split()}|{W}

def pair(path):
    raw=before_paper_result_overview(ROOT,path,(ROOT/path).read_bytes())
    return before_reasoncast_all_full_prose(ROOT,path,raw),raw

def test_every_prose_source_uses_exact_revision():
    assert set(json.loads((ROOT/'tests/reasoncast_all_full_prose_hashes.json').read_bytes())['files'])==FILES
    for path in FILES:
        assert pair(path)[0]!=pair(path)[1]
        with pytest.raises(AssertionError):
            before_reasoncast_all_full_prose(ROOT,path,pair(path)[1]+b'\n')

def test_paper_summary_and_technical_figure_values():
    old,y=map(yaml.safe_load,pair(P+'lab.yaml'))
    assert all(old[k]==y[k] for k in ('arxiv_id','authors','title','status','urls','verification'))
    s=y['sections']
    for t in ('Yangら','33.10%','32.63%','7.91%','9.59%','補正を見送らない'):
        assert t in s['overview']
    assert not any(t in s['overview'] for t in ('Lab','教材','29.289322'))
    assert all(t in s['evidence'] for t in ('15,696','3,049','15期間中13期間','ツール呼び出し頻度'))
    for a,b in zip(old['teaching_figures'],y['teaching_figures'],strict=True):
        for k in ('id','source','after','bars','maximum'):
            assert a.get(k)==b.get(k)
        assert [x['formula'] for x in a.get('steps',())]==[x['formula'] for x in b.get('steps',())]

def test_fixed_input_rules_and_rebuilt_data(tmp_path):
    def computation(v):
        t=ast.parse(v)
        for n in ast.walk(t):
            if isinstance(n,(ast.Module,ast.FunctionDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):
                del n.body[0]
            if isinstance(n,ast.Assign) and any(isinstance(k,ast.Subscript) and isinstance(k.slice,ast.Constant) and k.slice.value=='note' for k in n.targets):
                n.value.value=''
        return ast.dump(t)
    a,b=map(computation,pair(P+'run.py'))
    assert a==b
    a,b=map(json.loads,pair(P+'results.json'))
    assert a.pop('note')!=b.pop('note') and a==b
    p=tmp_path/'run.py';p.write_bytes(pair(P+'run.py')[1])
    subprocess.run([sys.executable,str(p)],check=True)
    assert (tmp_path/'results.json').read_bytes()==pair(P+'results.json')[1]
    a,b=pair(P+'model.js')
    assert re.sub(rb'  // .*\n',b'',b,count=1)==a

def test_sibling_widgets_exact_and_control_values_fixed():
    def render(raw):
        ns={}
        exec(compile(raw,W,'exec'),ns)
        return ns['widget']
    a,b=map(render,pair(W))
    for slug in ('scope-coupled-supply-chain-policies','onetrans-v2-cascade-unification',
                 'evaluation-choices-forecasting-leaderboard','harness-zero-distillation'):
        j=json.loads((ROOT/'papers'/slug/'results.json').read_bytes())
        assert a(j)==b(j)
    a,b=pair(P+'interactive.html')
    assert re.findall(rb'(?:name|value|src)="[^"]+"',a)==re.findall(rb'(?:name|value|src)="[^"]+"',b)
    assert b.count(b'data-guess')==1


def test_paper_overview_uses_matching_datasets_and_comparisons(tmp_path):
    from html import escape
    from paper_lab.build import build

    page_file = ROOT / (P + 'lab.yaml')
    article = yaml.safe_load(page_file.read_bytes())
    overview = article['sections'].pop('overview')
    previous = yaml.safe_load(before_paper_result_overview(ROOT, P + 'lab.yaml', page_file.read_bytes()))
    assert overview != previous['sections'].pop('overview')
    assert article == previous
    raw = (ROOT / (P + 'README.md')).read_bytes()
    assert raw.decode().split("## 論文の概要\n\n", 1)[1].split("\n\n## ", 1)[0] == overview
    assert all(s in overview for s in ('Chronos-2 small', 'Qwen3-32B', '3,049系列',
                                      '14期間', '32.63%', '33.10%', '34.40%',
                                      '平常期の2期間', '9.59%', '7.91%', '発注や在庫'))
    assert 'Lab' not in overview and '29.289322' not in overview
    assert raw.count(b'29.289322') == 1
    build(ROOT, site_dir=tmp_path)
    slug = P.split('/')[1]
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    rendered = (tmp_path / 'papers' / (slug + '.html')).read_text()
    paragraphs = overview.split("\n\n")
    assert all(escape(p.split('[論文の手法', 1)[0], quote=False) in rendered for p in paragraphs)
    assert 'https://arxiv.org/html/2608.15291v1' in rendered
