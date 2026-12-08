import json
from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT=Path(__file__).resolve().parents[1]
SLUG="tagr-live-sid"


def test_tagr_download_distinguishes_ad_revenue_and_synthetic_collisions(tmp_path):
    raw=(ROOT/"papers"/SLUG/"README.md").read_bytes()
    author,toy=raw.decode().split("## Labの例では")
    assert all(x in author for x in ("16.1%","4,000万人超","商品の流通総額ではありません","Cprが1.36","Colが0.39"))
    assert all(x in toy for x in ("4件すべてに同じID","60回","12回","同じ計算量"))
    site=tmp_path/"site"
    build(ROOT,site_dir=site)
    assert f'href="../downloads/{SLUG}/README.md"' in (site/"papers"/f"{SLUG}.html").read_text()
    dl=site/"downloads"/SLUG
    assert (dl/"README.md").read_bytes()==raw
    isolated=tmp_path/"r"
    isolated.mkdir()
    (isolated/"run.py").write_bytes((dl/"run.py").read_bytes())
    subprocess.run([sys.executable,str(isolated/"run.py")],cwd=isolated,check=True,timeout=30)
    base=(dl/"results.json").read_bytes()
    assert (isolated/"results.json").read_bytes()==base
    j=json.loads(base)
    assert j["spread"]["refreshed_ids"]==[0,1,2,3]
    assert j["collapse_counterexample"]["refreshed_ids"]==[0,0,0,0]
    assert [v["reward_updates"] for v in j["schedules"].values()]==[60,12]
