from pathlib import Path
import ast
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import yaml
from overview_predicate_revisions import before_overview_predicate_revision
from oxygenrec_author_overview import before_oxygenrec_author_overview, oxygenrec_author_overview_hash
from prose_preservation import before_oxygenrec_full_prose

ROOT=Path(__file__).resolve().parents[1]
P='papers/oxygenrec-v2-idgr/'
def files(name):
    current=(ROOT/(P+name)).read_bytes()
    prior = before_oxygenrec_author_overview(ROOT, P+name, current)
    return current,before_oxygenrec_full_prose(ROOT,P+name,prior)

def test_oxygenrec_primary_overview_and_reported_figures_preserved():
    new,old=map(yaml.safe_load,files('lab.yaml'))
    path = P+'lab.yaml'
    prior = before_oxygenrec_author_overview(ROOT, path, files('lab.yaml')[0])
    earlier = yaml.safe_load(before_overview_predicate_revision(ROOT, path, prior))
    assert earlier['sections']['overview']==old['sections']['overview']
    assert new['sections']['overview'] in (ROOT/P/'README.md').read_text()
    for key in ('source_review','verification','urls'):
        assert new[key]==old[key]
    assert [t['id'] for t in new['teaching_figures']]==[t['id'] for t in old['teaching_figures']]
    assert [s['formula'] for s in new['teaching_figures'][1]['steps']]==[s['formula'] for s in old['teaching_figures'][1]['steps']]
    for idx in (2,3):
        assert [r['cells'] for r in new['teaching_figures'][idx]['rows']]==[r['cells'] for r in old['teaching_figures'][idx]['rows']]
    evidence=new['sections']['evidence']
    assert all(v in evidence for v in ('一次資料','33.76%','33.89%','p=0.23','事前学習','追加学習'))
    assert '本文の§5では30億、付録G.2では7億' in new['sections']['what_we_did_not_verify']
    assert '教師あり学習の損失も加える' in new['sections']['implementation']

def test_oxygenrec_same_arithmetic_and_exact_download(tmp_path):
    def content(raw):
        data=json.loads(raw)
        data.pop('note')
        data['explorer'].pop('label')
        for r in data['explorer']['frames']:
            r.pop('note')
        return data
    current,old=files('results.json')
    assert content(current)==content(old)
    def code_structure(raw):
        tree=ast.parse(raw)
        tree.body=tree.body[1:]
        # Only presentation constants can change; the full numeric AST is compared.
        for node in ast.walk(tree):
            if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='names' for t in node.targets):
                assert len(node.value.elts)==3 and all(isinstance(e,ast.Constant) and isinstance(e.value,str) for e in node.value.elts)
                node.value=ast.Constant('display-names')
            if isinstance(node,ast.Dict):
                for i,k in enumerate(node.keys):
                    if isinstance(k,ast.Constant) and k.value in ('note','label'):
                        v=node.values[i]
                        if isinstance(v,ast.JoinedStr) and k.value=='label':
                            continue  # group/bar index label formats in the original are unchanged
                        node.values[i]=ast.Constant('display-description')
        return ast.dump(tree)
    assert code_structure(files('run.py')[0])==code_structure(files('run.py')[1])
    run=tmp_path/'run.py'
    shutil.copyfile(ROOT/P/'run.py',run)
    subprocess.run([sys.executable,str(run)],check=True)
    assert (tmp_path/'results.json').read_bytes()==current

def test_oxygenrec_teacher_figure_fits_and_describes_no_inference_future():
    data=ET.fromstring(files('figures/privilege.svg')[0])
    assert data.get('viewBox')=='0 0 440 470'
    ns='{http://www.w3.org/2000/svg}'
    assert '配信時には将来の行動を使わない' in data.find(ns+'desc').text
    for node in data.findall('.//'+ns+'text'):
        width=sum(1 if ord(c)>255 else .59 for c in node.text)*int(node.get('font-size'))
        assert int(node.get('x'))+width<440

def test_latest_oxygenrec_overview_separates_offline_and_online(tmp_path):
    import pytest
    from hashlib import sha256
    from paper_lab.build import build

    raw=(ROOT/P/'lab.yaml').read_bytes()
    prior=before_oxygenrec_author_overview(ROOT,P+'lab.yaml',raw)
    new,old=map(yaml.safe_load,(raw,prior))
    overview=new['sections'].pop('overview')
    old['sections'].pop('overview')
    assert new.pop('summary') != old.pop('summary')
    assert new==old
    mechanism, logged, online=overview.split('\n\n')
    assert '後の行動をモデルに渡しません' in mechanism
    assert all(word in logged for word in ('1か月分','翌日','4.62%','5.54%','5.64%','33.76%','33.89%','下回りました'))
    assert all(word in online for word in ('6つの配信面','当時使っていたモデル','5〜8日間','1.61〜4.44%','4.25%','2.34%','p=0.23','当てはめることはできません'))
    assert 'Lab' not in overview
    for path in (P+'lab.yaml',P+'README.md'):
        current=(ROOT/path).read_bytes()
        before=before_oxygenrec_author_overview(ROOT,path,current)
        assert oxygenrec_author_overview_hash(ROOT,path,sha256(before).hexdigest(),'sha256')==sha256(current).hexdigest()
        with pytest.raises(AssertionError):
            before_oxygenrec_author_overview(ROOT,path,current+b'\n')
    site=tmp_path/'site'
    slug=P.split('/')[1]
    assert len(build(root=ROOT,site_dir=site))==124
    article=(site/'papers'/f'{slug}.html').read_text()
    assert all(phrase in article for phrase in ('OxygenREC-v2で5.64%','取引総額が4.25%増え','p=0.23','id="overview"'))
    assert (site/'downloads'/slug/'README.md').read_bytes()==(ROOT/P/'README.md').read_bytes()
