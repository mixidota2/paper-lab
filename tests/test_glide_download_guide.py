from pathlib import Path
import json
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "glide-spotify-sid"


def test_glide_guide_distinguishes_stream_lift_from_candidate_share(tmp_path):
    raw = (ROOT / "papers" / SLUG / "README.md").read_bytes()
    author, lab = raw.decode().split("## 追加経路の割合が同じでも")
    assert all(s in author for s in ("過去28日間に10分未満", "21日間", "5.4%", "14.3%", "34%は表示の内訳"))
    assert "13.4件" not in author
    assert all(s in lab for s in ("13.4件", "17%減", "3,600トークン", "81トークン"))
    site = tmp_path / "site"
    build(ROOT, site_dir=site)
    page = (site / "papers" / f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in page
    dl = site / "downloads" / SLUG
    assert (dl / "README.md").read_bytes() == raw
    expected = (dl / "results.json").read_bytes()
    isolated = tmp_path / "run"
    isolated.mkdir()
    (isolated / "run.py").write_bytes((dl / "run.py").read_bytes())
    subprocess.run([sys.executable, str(isolated / "run.py")], cwd=isolated, check=True, timeout=30)
    assert (isolated / "results.json").read_bytes() == expected
    exp = json.loads(expected)["experiments"]
    assert {row["channel_share_percent"] for row in exp[0]["metrics"].values()} == {34.0}
    assert {row["treatment_expected_events"] for row in exp[0]["metrics"].values()} == {8.3, 10.0, 11.7, 13.4}
    assert exp[1]["metrics"]["100"]["soft_plus_recent_sid_tokens"] == 81
