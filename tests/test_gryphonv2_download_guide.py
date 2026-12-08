import json
from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT=Path(__file__).resolve().parents[1]
SLUG="gryphon-v2-cascade"


def test_gryphonv2_download_preserves_separate_test_comparators(tmp_path):
    raw=(ROOT/"papers"/SLUG/"README.md").read_bytes()
    author,toy=raw.decode().split("## Labの計算例では")
    assert all(x in author for x in ("1.41%","1.62%","応答時間は同程度","約4倍","0.2983","0.5654"))
    assert all(x in toy for x in ("0.30","0.48","2,400回","実際に曲を再生"))
    site=tmp_path/"site"
    build(ROOT,site_dir=site)
    page=(site/"papers"/f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in page
    dl=site/"downloads"/SLUG
    assert (dl/"README.md").read_bytes()==raw
    isolated=tmp_path/"r"
    isolated.mkdir()
    (isolated/"run.py").write_bytes((dl/"run.py").read_bytes())
    subprocess.run([sys.executable,str(isolated/"run.py")],cwd=isolated,check=True,timeout=30)
    base=(dl/"results.json").read_bytes()
    assert (isolated/"results.json").read_bytes()==base
    rows=json.loads(base)["experiments"][0]["metrics"]
    assert [x["teacher_mae"] for x in rows.values()]==[.30,.48,0]
