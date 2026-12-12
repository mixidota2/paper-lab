import json
import re
from pathlib import Path
import subprocess

import pytest
import yaml

from grace_reader_06 import before_grace_reader_06, grace_reader_06_hash, grace_reader_06_receipt
from paper_result_overviews import ids
from prose_preservation import grace_full_prose_row, reading_prose_hash

ROOT = Path(__file__).resolve().parents[1]
P = 'papers/grace-meta-ads-gtm-serving/'


def test_grace_receipt_keeps_exact_ancestry_and_boundaries():
    rows = grace_reader_06_receipt(ROOT)
    assert set(rows) == {P + k for k in ('README.md','method.md','mapping.md','lab.yaml')}
    early = json.loads((ROOT/'tests/reading_prose_revision_hashes.json').read_bytes())['files']
    overview_receipt = json.loads((ROOT/'tests/paper_overview_hashes.json').read_bytes())['files']
    for path, row in rows.items():
        current = (ROOT/path).read_bytes()
        previous = before_grace_reader_06(ROOT,path,current)
        assert ids(previous) == row['before'] and ids(current) == row['after']
        with pytest.raises(AssertionError):
            before_grace_reader_06(ROOT,path,current+b'\n')
        for alg in ('blob','sha256'):
            assert grace_reader_06_hash(ROOT,path,row['before'][alg],alg) == row['after'][alg]
            start = early.get(path, overview_receipt.get(path, grace_full_prose_row(ROOT,path)))
            assert reading_prose_hash(ROOT,path,start['before'][alg] if 'before' in start else start['before_'+alg],alg) == row['after'][alg]
            with pytest.raises(AssertionError):
                grace_reader_06_hash(ROOT,path,row['after'][alg],alg)
    raw=(ROOT/(P+'lab.yaml')).read_bytes()
    old,new=map(yaml.safe_load, [before_grace_reader_06(ROOT,P+'lab.yaml',raw), raw])
    assert old.keys() == new.keys()
    assert all(old[k]==new[k] for k in old if k not in ('question','summary','sections','core_idea','teaching_figures'))
    assert old['sections'].keys()==new['sections'].keys()
    for a,b in zip(old['teaching_figures'],new['teaching_figures'],strict=True):
        assert all(a[k]==b[k] for k in ('id','kind','after','source','locator'))
        assert [v['formula'] for v in a.get('steps',[])]==[v['formula'] for v in b.get('steps',[])]
    assert old['teaching_figures'][-1]['rows']==new['teaching_figures'][-1]['rows']
    assert all(s not in new['sections']['overview'] for s in ('Lab','架空','画面'))
    for name in ('run.py','results.json'):
        base = subprocess.check_output(['git','show','76eac61e272ac936e50edc98938542ee2c2d356c:'+P+name],cwd=ROOT)
        assert (ROOT/(P+name)).read_bytes() == base


def test_all_four_widget_frames_have_same_input_and_result_cells():
    path = P+'method.md'
    raw=(ROOT/path).read_bytes()
    before = before_grace_reader_06(ROOT,path,raw)
    def states(source):
        doc = source.decode()
        options = re.findall(r'<option value="([0-9])">([^<]+)</option>', doc)
        frames = json.loads(re.search(r'<script type="application/json" data-frames>(.*?)</script>',doc).group(1))
        def state(html):
            return [[x.replace('棄却','対象外') for x in re.findall(r'<td>(.*?)</td>', row)]
                    for row in re.findall(r'<tr>(.*?)</tr>', html) if '<td>' in row]
        assert len(frames)==4
        return options,[state(html) for html in frames]
    assert states(raw)==states(before)
