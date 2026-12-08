import json
from pathlib import Path

from paper_lab.build import build


ROOT = Path(__file__).resolve().parents[1]
SLUG = "forecast-critic"
PAPER = ROOT / "papers" / SLUG


def test_forecast_critic_download_readme_and_scoring_boundaries(tmp_path):
    raw = (PAPER / "README.md").read_bytes()
    author, example = raw.decode().split("## Labの人工例では、警告を出す基準だけを変える")
    assert "0.3417" in author and "0.2624" in author and "修正する前と後の差ではありません" in author
    assert "論文の加重F1やM5の成績は再現しません" in example
    assert "配布した `run.py` だけでは動きません" in example
    data = json.loads((PAPER / "results.json").read_bytes())
    assert data["explorer"]["default"] == 5
    frames = {i["value"]: i["bars"] for i in data["explorer"]["frames"]}
    assert [a["value"] for a in frames[5]] == [100.0, 83.3333]
    assert [a["value"] for a in frames[10]] == [None, 0.0]
    build(ROOT, site_dir=tmp_path)
    assert (tmp_path / "downloads" / SLUG / "README.md").read_bytes() == raw
    assert f'href="../downloads/{SLUG}/README.md"' in (tmp_path / "papers" / f"{SLUG}.html").read_text()
