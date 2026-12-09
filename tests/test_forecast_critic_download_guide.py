import json
import pytest
import yaml
from forecast_critic_reader_09 import before_forecast_critic_reader_09
from pathlib import Path

from paper_lab.build import build


ROOT = Path(__file__).resolve().parents[1]
SLUG = "forecast-critic"
PAPER = ROOT / "papers" / SLUG


def test_forecast_critic_download_readme_and_scoring_boundaries(tmp_path):
    raw = (PAPER / "README.md").read_bytes()
    author, example = raw.decode().split("## Labの人工例では、警告を出す基準だけを変える")
    assert "0.3417" in author and "0.2624" in author and "予測を修正すると精度が上がるかまでは調べていません" in author
    overview = yaml.safe_load((PAPER / "lab.yaml").read_bytes())["sections"]["overview"]
    assert overview in author
    for fact in ("89件", "393件", "過去120日間", "次の28日間", "10パーセンタイル", "90パーセンタイル", "件数ではありません", "比較した5つの設定"):
        assert fact in overview, fact
    with pytest.raises(AssertionError):
        before_forecast_critic_reader_09(ROOT, "papers/forecast-critic/README.md", raw+b"\n")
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
