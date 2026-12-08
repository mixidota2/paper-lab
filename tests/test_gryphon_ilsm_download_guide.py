import json
from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "gryphon-ilsm"


def test_gryphon_ilsm_download_separates_paper_results_from_fixed_scores(tmp_path):
    raw = (ROOT / "papers" / SLUG / "README.md").read_bytes()
    author, example = raw.decode().split("## Labの人工例")
    assert all(t in author for t in ("82.09%", "85.52%", "4%を無作為", "3,000曲から1,000曲", "0.25%増", "従来と同等だったとも言えません"))
    assert all(t in example for t in ("手で決めた点", "Dは採点前に候補から外れます", "上限は50%", "計6条件"))
    site = tmp_path / "site"
    build(ROOT, site_dir=site)
    article = (site / "papers" / f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in article
    downloads = site / "downloads" / SLUG
    assert (downloads / "README.md").read_bytes() == raw
    isolated = tmp_path / "isolated"
    isolated.mkdir()
    run = isolated / "run.py"
    run.write_bytes((downloads / "run.py").read_bytes())
    subprocess.run([sys.executable, str(run)], cwd=isolated, check=True, timeout=30)
    result = (isolated / "results.json").read_bytes()
    assert result == (downloads / "results.json").read_bytes()
    cases = json.loads(result)["cases"]
    assert [c["item_recall@2"] for c in cases] == [0.5, 0.5, 0.5, 0.5, 1.0, 1.0]
    assert [c["reachable_recall_ceiling"] for c in cases] == [0.5, 0.5, 0.5, 0.5, 1.0, 1.0]
