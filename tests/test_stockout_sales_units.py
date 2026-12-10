from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import pytest
from paper_lab.build import build
from stockout_sales_units import PATHS, PREFIX, before_stockout_sales_units, stockout_sales_units_hash

ROOT=Path(__file__).resolve().parents[1]
SLUG='stockout-label-policy-sales'


def test_units_in_article_and_downloads(tmp_path):
    site=tmp_path/'site'
    build(ROOT,site_dir=site)
    article=(site/'papers'/f'{SLUG}.html').read_text()
    overview=article.split('<section id="overview"',1)[1].split('</section>',1)[0]
    assert '正規化済みの販売値' in overview and '売上金額でも' in overview
    assert '営業時間内' in article and '架空の販売個数' in article
    for path in PATHS:
        raw=(ROOT/path).read_bytes()
        prior=before_stockout_sales_units(ROOT,path,raw)
        assert stockout_sales_units_hash(ROOT,path,sha256(prior).hexdigest(),'sha256')==sha256(raw).hexdigest()
        assert (site/'downloads'/SLUG/Path(path).name).read_bytes()==raw
        with pytest.raises(AssertionError):
            before_stockout_sales_units(ROOT,path,raw+b'\n')


def test_language_changes_do_not_change_the_experiment(tmp_path):
    path=PREFIX+'results.json'
    now=(ROOT/path).read_bytes()
    prior=before_stockout_sales_units(ROOT,path,now)
    a,b=(json.loads(raw) for raw in (prior,now))
    assert all('個です' in frame['note'] for frame in b['explorer']['frames'])
    for x in (a,b):
        for frame in x['explorer']['frames']:
            del frame['note']
            for bar in frame['bars']:
                del bar['label']
    assert a==b
    (tmp_path/'run.py').write_bytes((ROOT/(PREFIX+'run.py')).read_bytes())
    subprocess.run([sys.executable, '-S','run.py'],cwd=tmp_path,check=True)
    assert (tmp_path/'results.json').read_bytes()==now
