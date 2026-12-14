import json
import subprocess
import sys
from html.parser import HTMLParser
from math import isclose
from pathlib import Path

from paper_lab.build import build

ROOT=Path(__file__).resolve().parents[1]
SLUG='fafe-goyal-multilocation-newsvendor'
SRC=ROOT/'papers'/SLUG


def test_regeneration_analytic_fixture_and_independent_integral(tmp_path):
    out=tmp_path/'results.json'
    subprocess.run([sys.executable, SRC/'run.py', '--out', out], check=True)
    assert out.read_bytes()==(SRC/'results.json').read_bytes()
    rows=json.loads(out.read_bytes())
    reference=json.loads((SRC/'fafe-reference-sweep.json').read_bytes())
    fields=('initial_per_store','holding_cost','backlog_cost','transfer_cost','expected_total_cost','transferred_units')
    assert rows['kind']=='synthetic'
    assert rows['verification']=={'mechanism':'PARTIAL','performance':'NOT TESTED','scaling':'NOT TESTED','production_applicability':'NOT TESTED'}
    assert len(rows['policies'])==len(reference['sweep'])==101
    for row, expected in zip(rows['policies'], reference['sweep']):
        assert row['unit_transfer_cost']==expected['transfer_cost']
        for field,want in zip(fields,expected['expected'],strict=True):
            assert isclose(row['joint_stocking'][field],want,rel_tol=0,abs_tol=1e-11)
        assert row['joint_stocking']['expected_total_cost']<=row['independent_stocking']['expected_total_cost']
    assert {x['cost'] for x in rows['route_example']['matchings']}=={4,6}


def test_native_document_scopes_and_self_contained_download(tmp_path):
    labs=build(root=ROOT, site_dir=tmp_path)
    lab=next(lab for lab in labs if lab.id==SLUG)
    assert all(x in lab.sections['overview'] for x in ('3,486','2,000','53.34%','10.06%','実店舗'))
    assert all(x not in lab.sections['overview'] for x in ('1.415117','小実験','<iframe','Labが作った'))
    assert lab.sections['overview'].strip() in (SRC/'README.md').read_text()
    page=(tmp_path/'papers'/f'{SLUG}.html').read_text()
    class Tags(HTMLParser):
        nodes=[]
        def handle_starttag(self, tag, attrs):
            self.nodes.append((tag,dict(attrs)))
    parsed=Tags()
    parsed.feed(page)
    path=f'../downloads/{SLUG}/interactive.html'
    assert [(a['src'],a['sandbox']) for t,a in parsed.nodes if t=='iframe']==[(path,'allow-scripts')]
    assert any(t=='a' and a.get('href')==path for t,a in parsed.nodes)
    target=tmp_path/'downloads'/SLUG
    names=('lab.yaml','README.md','method.md','experiment.md','mapping.md','validation.md','run.py','results.json',
           'render.py','copy.json','interactive.html','model.js','interactive.js','fafe-reference-sweep.json',
           'independent_oracle.py','dom.test.cjs','model.test.cjs')
    assert set(f.name for f in target.iterdir())==set(names)
    for name in names:
        assert (target/name).read_bytes()==(SRC/name).read_bytes()
    subprocess.run([sys.executable,target/'render.py'],check=True)
    assert (target/'interactive.html').read_bytes()==(SRC/'interactive.html').read_bytes()


def test_catalog_requires_new_id_without_accepting_a_replacement():
    import pytest
    from catalog_expectations import assert_catalog
    ids={f.parent.name for f in (ROOT/'papers').glob('*/lab.yaml')}
    assert_catalog(ids)
    with pytest.raises(AssertionError):
        assert_catalog(ids-{SLUG})
    with pytest.raises(AssertionError):
        assert_catalog((ids-{SLUG})|{'invented-replacement'})
