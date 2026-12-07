from pathlib import Path

import yaml

from paper_lab.build import build
from paper_result_overviews import before_paper_result_overview

ROOT = Path(__file__).resolve().parents[1]
SLUG = "genpage-netflix-homepage"
P = f"papers/{SLUG}"
LATENCY = "ホーム画面の推薦を返すまでの処理時間"


def test_genpage_homepage_latency_is_not_video_playback(tmp_path):
    rel = f"{P}/lab.yaml"
    current = (ROOT / rel).read_bytes()
    prior = yaml.safe_load(before_paper_result_overview(ROOT, rel, current))
    article = yaml.safe_load(current)
    readme = (ROOT / P / "README.md").read_text()
    overview = article["sections"]["overview"]
    assert readme.split("## 論文の概要\n\n", 1)[1].startswith(overview + "\n\n")
    assert "人工例" not in overview and "run.py" not in overview
    assert all(s in overview for s in ("14日間", "従来比で0.24%", "0.17〜0.30%", LATENCY + "も20%短く", "候補生成も置き換える構成"))
    assert LATENCY in article["summary"]
    assert "作品の再生開始や動画配信の速さを測った結果ではない" in article["sections"]["evidence"]
    assert "作品の再生開始や動画配信の速さではありません" in readme
    for row in (prior, article):
        row.pop("summary")
        for section in ("overview", "evidence"):
            row["sections"].pop(section)
    assert prior == article
    build(ROOT, site_dir=tmp_path)
    assert LATENCY in (tmp_path / "papers" / f"{SLUG}.html").read_text()
    assert (tmp_path / "downloads" / SLUG / "README.md").read_text() == readme
