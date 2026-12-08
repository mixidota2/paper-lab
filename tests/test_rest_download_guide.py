from pathlib import Path
import json
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "rest-sequence-ranking"


def test_rest_guide_keeps_ad_features_and_replays_download(tmp_path):
    site = tmp_path / "site"
    build(ROOT, site_dir=site)
    download = site / "downloads" / SLUG
    raw = (ROOT / "papers" / SLUG / "README.md").read_bytes()
    assert (download / "README.md").read_bytes() == raw
    author, toy = raw.decode().split("## Labの計算例では")
    assert all(t in author for t in ("候補ごとの表現と広告の特徴", "0.07%", "0.12%", "1.31%", "11.93%"))
    assert all(t in toy for t in ("−0.016", "−0.336", "この別の例は画面の棒には含まれません"))
    assert "0.336" not in author
    page = (site / "papers" / f"{SLUG}.html").read_text()
    assert "履歴だけから購入" not in page
    assert "履歴を処理した結果と候補広告の特徴" in page
    assert f'href="../downloads/{SLUG}/README.md"' in page
    assert (download.parent / "_toy_common.py").is_file()
    baseline = (download / "results.json").read_bytes()
    (download / "results.json").unlink()
    subprocess.run([sys.executable, str(download / "run.py")], cwd=download.parent, check=True, timeout=30)
    assert (download / "results.json").read_bytes() == baseline
    results = json.loads(baseline)
    values = {f["value"]: [b["value"] for b in f["bars"]] for f in results["explorer"]["frames"]}
    assert values[0] == [0.016, 0.016]
    assert values[0.2] == [0.016, 0.336]
