import json
from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]


def test_tgr_download_distinguishes_four_studies_and_replays_shared_helper(tmp_path):
    raw = (ROOT / "papers/tgr/README.md").read_bytes()
    paper, toy = raw.decode().split("## Labの人工例")
    assert all(t in paper for t in ("3.57%", "0.60%", "1.22%", "13.09%", "最大500件", "四つを同時に入れた実験ではない", "購入率が13.09%伸びたとは言えません"))
    assert all(t in toy for t in ("72.9%", "59.049%", "配布版の結果", "../_toy_common.py"))
    site = tmp_path / "site"
    build(ROOT, site_dir=site)
    assert 'href="../downloads/tgr/README.md"' in (site / "papers/tgr.html").read_text()
    assert (site / "downloads/tgr/README.md").read_bytes() == raw
    isolated = tmp_path / "isolated"
    (isolated / "tgr").mkdir(parents=True)
    for name in ("_toy_common.py", "tgr/run.py"):
        (isolated / name).write_bytes((site / "downloads" / name).read_bytes())
    subprocess.run([sys.executable, "tgr/run.py"], cwd=isolated, check=True, timeout=30)
    result = (isolated / "tgr/results.json").read_bytes()
    assert result == (site / "downloads/tgr/results.json").read_bytes()
    frames = json.loads(result)["explorer"]["frames"]
    assert [f["bars"][1]["value"] for f in frames[:5]] == [90.0, 81.0, 72.9, 65.61, 59.049]
