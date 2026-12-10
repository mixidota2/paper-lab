import json
from pathlib import Path
import subprocess
import sys

import yaml
from gryphon_author_overview import before_gryphon_author_overview

from paper_lab.build import build

ROOT=Path(__file__).resolve().parents[1]
SLUG="gryphon-v2-cascade"


def test_gryphonv2_download_preserves_separate_test_comparators(tmp_path):
    raw=(ROOT/"papers"/SLUG/"README.md").read_bytes()
    author,toy=raw.decode().split("## Labの計算例では")
    path=f"papers/{SLUG}/lab.yaml"
    lab=(ROOT/path).read_bytes()
    current=yaml.safe_load(lab)
    previous=yaml.safe_load(before_gryphon_author_overview(ROOT,path,lab))
    overview=current['sections'].pop('overview')
    assert overview!=previous['sections'].pop('overview')
    card=current.pop('summary')
    assert card!=previous.pop('summary') and current==previous
    assert author.split("## 論文の概要\n\n",1)[1].startswith(overview+"\n\n")
    readme_path=f"papers/{SLUG}/README.md"
    old_readme=before_gryphon_author_overview(ROOT,readme_path,raw)
    assert raw.split("## Sonaの報告と照合すると".encode(),1)[1]==old_readme.split("## Sonaの報告と照合すると".encode(),1)[1]
    assert "3.81%から56.54%" in overview and "並び順や利用者の好みではありません" in overview
    assert "10曲のうち何割が重なったか" in overview and "1.41%" in overview
    assert all(x in author for x in ("1.41%","1.62%","応答時間は同程度","約4倍","0.2983","0.5654"))
    assert all(x in toy for x in ("0.30","0.48","2,400回","実際に曲を再生"))
    site=tmp_path/"site"
    build(ROOT,site_dir=site)
    page=(site/"papers"/f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in page
    section=page.split('<section id="overview"',1)[1].split("</section>",1)[0]
    assert all(p in section for p in overview.split("\n\n"))
    assert "Lab" not in overview
    assert card in (site/"index.html").read_text()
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
