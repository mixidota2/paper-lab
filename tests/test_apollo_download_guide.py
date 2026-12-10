from pathlib import Path
import json
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "apollopfn"


def test_apollo_guide_distinguishes_author_results_from_timing_example(tmp_path):
    raw = (ROOT / "papers" / SLUG / "README.md").read_bytes()
    author, toy = raw.decode().split("## Labの計算例では")
    assert all(s in author for s in ("12条件中11条件", "約5.7%", "2.088（TabPFN-TSは2.599）", "1.275（同1.251）", "平方根",
                                     "10条件のうち3条件", "0.110から0.106", "0.135から0.126"))
    assert "2.25" not in author
    assert "ApolloPFNを動かした結果でも" in toy
    site = tmp_path / "site"
    build(ROOT, site_dir=site)
    paper = (site / "papers" / f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in paper
    dl = site / "downloads" / SLUG
    assert (dl / "README.md").read_bytes() == raw
    assert (dl.parent / "_toy_common.py").is_file()
    prior = (dl / "results.json").read_bytes()
    (dl / "results.json").unlink()
    subprocess.run([sys.executable, str(dl / "run.py")], cwd=dl.parent, check=True, timeout=30)
    assert (dl / "results.json").read_bytes() == prior
    frames = json.loads(prior)["explorer"]["frames"]
    assert [x["value"] for x in frames] == list(range(-4, 5))
    assert [x["bars"][0]["value"] for x in frames] == [2.25] * 9
    assert [x["bars"][1]["value"] for x in frames] == [4.5, 4.5, 3.0, 1.5, 0, 1.5, 3.0, 4.5, 4.5]
