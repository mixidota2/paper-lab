from pathlib import Path
import json
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "sid-ope-hierarchy"


def test_sid_ope_guide_distinguishes_oracle_validation_from_toy(tmp_path):
    raw = (ROOT / "papers" / SLUG / "README.md").read_bytes()
    author, toy = raw.decode().split("## Labの計算例では")
    assert all(s in author for s in ("0.155", "0.087", "真値が分かる別の検証", "k-means", "OffCEM", "0.167倍から0.300倍"))
    assert "151.423" not in author
    assert "論文や実際の配信で最適なグループ数を示すものではありません" in toy
    site = tmp_path / "site"
    build(ROOT, site_dir=site)
    assert f'href="../downloads/{SLUG}/README.md"' in (site / "papers" / f"{SLUG}.html").read_text()
    dl = site / "downloads" / SLUG
    assert (dl / "README.md").read_bytes() == raw
    isolated = tmp_path / "run"
    isolated.mkdir()
    (isolated / "run.py").write_bytes((dl / "run.py").read_bytes())
    subprocess.run([sys.executable, str(isolated / "run.py")], cwd=isolated, check=True, timeout=30)
    expected = (dl / "results.json").read_bytes()
    assert (isolated / "results.json").read_bytes() == expected
    metrics = list(json.loads(expected)["experiments"][0]["metrics"].values())
    assert [m["mean_ESS"] for m in metrics] == [600.0, 151.423, 6.94, 5.519]
    assert [m["SNIPS_RMSE"] for m in metrics] == [0.340282, 0.102144, 0.242586, 0.28006]
