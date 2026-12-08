from pathlib import Path
import json
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "oneranker-ads"
PAPER = ROOT / "papers" / SLUG


def test_oneranker_download_distinguishes_rollout_from_holdback(tmp_path):
    raw = (PAPER / "README.md").read_bytes()
    author, lab = raw.decode().split("## Labは二つの人工例を別に計算した")
    assert all(t in author for t in ("配信の5%に入れた段階", "1.3427%", "0.7190%", "配信の5%を従来方式に戻す", "2%高かった"))
    assert "2.5" not in author
    assert "同じ順番に並んだかではありません" in lab
    site = tmp_path / "site"
    build(ROOT, site_dir=site)
    page = (site / "papers" / f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in page
    dl = site / "downloads" / SLUG
    assert (dl / "README.md").read_bytes() == raw
    previous = (dl / "results.json").read_bytes()
    (dl / "results.json").unlink()
    subprocess.run([sys.executable, str(dl / "run.py")], cwd=dl, check=True, timeout=30)
    assert (dl / "results.json").read_bytes() == previous
    j = json.loads(previous)
    assert list(j["metrics"]["shared"].values()) == [2.5, 2.5]
    assert list(j["metrics"]["task_conditioned"].values()) == [0.0, 0.0]
    assert {r["step"]: r["top2_disagreement"] for r in j["alignment"]} == {0: 1, 10: 1, 50: 0, 200: 0}
