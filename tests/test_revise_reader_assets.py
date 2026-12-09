"""The REVISE reader prose changes without modifying any test inputs or outputs."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest
import yaml

from prose_preservation import (before_revise_reader_assets, revise_reader_assets_rows,
                                revise_reader_assets_hash, before_revise_summary_followup,
                                revise_summary_followup_hash)

ROOT=Path(__file__).resolve().parents[1]
P='papers/revise-recovery/'


def contents(name):
    path=P+name
    data=(ROOT/path).read_bytes()
    return before_revise_reader_assets(ROOT,path,data),data


def test_revise_reader_assets_require_exact_transition():
    names=('lab.yaml','method.md','results.json','run.py','figures/impact.svg','figures/certificate.svg')
    rows=revise_reader_assets_rows(ROOT)
    assert rows.keys()=={P+n for n in names}
    for name in names:
        before,after=contents(name)
        path=P+name
        row=rows[path]
        old_after = before_revise_summary_followup(ROOT, path, after)
        for which,data in (('before',before),('after',old_after)):
            receipt=row.get('later',{}).get('after') if which=='after' else None
            assert hashlib.sha256(data).hexdigest()==(receipt['sha256'] if receipt else row[which+'_sha256'])
            assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==(receipt['blob'] if receipt else row[which+'_blob'])
        for alg in ('sha256','blob'):
            assert revise_reader_assets_hash(ROOT,path,row['before_'+alg],alg)==revise_summary_followup_hash(ROOT,path,row.get('later',{}).get('after',{}).get(alg,row['after_'+alg]),alg)
            if row['prior_spans']:
                with pytest.raises(AssertionError): revise_reader_assets_hash(ROOT,path,'0'*len(row['before_'+alg]),alg)
        with pytest.raises(AssertionError): before_revise_reader_assets(ROOT,path,after+b'\n')


def test_revise_invariants(tmp_path):
    def logic(text):
        tree=ast.parse(text)
        assert ast.get_docstring(tree)
        del tree.body[0]
        for node in ast.walk(tree):
            if isinstance(node,ast.Dict):
                for key,value in zip(node.keys,node.values):
                    if isinstance(key,ast.Constant) and key.value in {'note','name'}:
                        assert isinstance(value,ast.Constant) and isinstance(value.value,str)
                        value.value='<reader text>'
        return ast.dump(tree)
    assert len(set(map(logic,contents('run.py'))))==1
    old,new=map(json.loads,contents('results.json'))
    for data in (old,new):
        data.pop('note')
        for exp in data['experiments']: exp.pop('name')
    assert old==new
    for name in ('method.md','figures/impact.svg','figures/certificate.svg'):
        assert len(set(contents(name)))==1
    script=tmp_path/'run.py'
    script.write_bytes(contents('run.py')[1])
    for _ in range(2):
        subprocess.run([sys.executable,'-I','-S',str(script)],capture_output=True,check=True)
        assert (tmp_path/'results.json').read_bytes()==contents('results.json')[1]
    old,actual=contents('lab.yaml')
    old,new=map(yaml.safe_load,(old,before_revise_summary_followup(ROOT,P+'lab.yaml',actual)))
    assert {k for k in old if old[k]!=new[k]}=={'sections'}
    assert {k for k in old['sections'] if old['sections'][k]!=new['sections'][k]}=={'overview','evidence','implementation'}
    link = '[論文の概要と再実行の手順をダウンロード](../downloads/revise-recovery/README.md)'
    assert new['sections']['implementation']==old['sections']['implementation']+'\n\n'+link
    overview=new['sections']['overview']
    for clue in ('分岐条件','完了済みなら結果を再利用','15,939回','同じ依存関係の情報','43.6%','5.9%','分散環境での障害復旧'):
        assert clue in overview
    assert 'Lab' not in overview and '教材' not in overview
    assert all(x in new['sections']['evidence'] for x in ('0.207ミリ秒','0.0026ミリ秒','800回'))


def test_legacy_registration_sources_compose():
    from prose_preservation import revised_hash
    for filename,key in [('main_105_catalog.json','source_hashes'),('main_107_catalog.json','source_hashes'),('trial_trace_baseline.json','sources')]:
        data=json.loads((ROOT/'tests'/filename).read_text())[key]
        for path,prior in data.items():
            if path.startswith(P):
                assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==revised_hash(ROOT,path,prior)


def test_exact_overview_and_earlier_full_rewrite_compose_with_new_stage():
    from prose_preservation import (
        reading_prose_hash,revised_hash,yomiyasu_hash,arxiv_versioned_overview_hash,
        revise_full_rewrite_hash,
    )
    overview=json.loads((ROOT/'tests/arxiv_versioned_overview_hashes.json').read_text())
    ov=overview['files']
    first=json.loads((ROOT/'tests/revise_full_rewrite_hashes.json').read_text())['files']
    yom=json.loads((ROOT/'tests/yomiyasu_revision_hashes.json').read_text())['files']
    orig=json.loads((ROOT/'tests/prose_revision_hashes.json').read_text())['files']
    for p,end in revise_reader_assets_rows(ROOT).items():
        for alg in ('sha256','blob'):
            before='before_'+alg
            after='after_'+alg
            start=end[before]
            if p in first:
                assert revise_full_rewrite_hash(ROOT,p,first[p][before],alg)==start
                start=first[p][before]
            if p in ov:
                assert arxiv_versioned_overview_hash(ROOT,p,ov[p][before],alg)==start
                start=ov[p][before]
            assert reading_prose_hash(ROOT,p,start,alg)==revise_summary_followup_hash(ROOT,p,end.get('later',{}).get('after',{}).get(alg,end[after]),alg)
            if p in yom:
                assert yomiyasu_hash(ROOT,p,yom[p][before],alg)==revise_summary_followup_hash(ROOT,p,end.get('later',{}).get('after',{}).get(alg,end[after]),alg)
            if p in orig:
                assert revised_hash(ROOT,p,orig[p][before],alg)==revise_summary_followup_hash(ROOT,p,end.get('later',{}).get('after',{}).get(alg,end[after]),alg)
            if end['prior_spans']:
                with pytest.raises(AssertionError):
                    reading_prose_hash(ROOT,p,'0'*len(start),alg)



def test_reader_summary_explains_author_comparison_in_catalog_article_and_download(tmp_path):
    from paper_lab.build import build
    from html import escape
    path = P + 'lab.yaml'
    raw = (ROOT / path).read_bytes()
    old = yaml.safe_load(before_revise_summary_followup(ROOT, path, raw))
    new = yaml.safe_load(raw)
    summary, overview = new['summary'], new['sections']['overview']
    assert all(term in summary for term in ('43.6%', '5.9%', 'LangGraph'))
    assert all(term in overview for term in ('15,939回', '15,000回', '7.8回', '4.4回', '711ミリ秒', '669ミリ秒', '分散環境での障害復旧'))
    assert new['summary'] != old['summary'] and 'Lab' not in overview
    new['summary'] = old['summary']
    new['sections']['overview'] = old['sections']['overview']
    assert new == old
    readme = (ROOT / (P + 'README.md')).read_bytes()
    prior = before_revise_summary_followup(ROOT, P + 'README.md', readme)
    cut = '## Labの人工例'.encode()
    assert readme.split(cut, 1)[1] == prior.split(cut, 1)[1]
    with pytest.raises(AssertionError):
        before_revise_summary_followup(ROOT, P + 'README.md', readme + b'\n')
    assert overview in readme.decode()
    build(ROOT, site_dir=tmp_path)
    assert escape(summary, quote=False) in (tmp_path / 'index.html').read_text()
    paper = (tmp_path / 'papers/revise-recovery.html').read_text()
    section = paper.split('<section id="overview"', 1)[1].split('</section>', 1)[0]
    assert all(escape(p, quote=False) in section for p in overview.split('\n\n'))
    assert (tmp_path / 'downloads/revise-recovery/README.md').read_bytes() == readme
