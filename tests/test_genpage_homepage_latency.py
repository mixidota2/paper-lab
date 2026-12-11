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


def test_genpage_keeps_live_exposure_separate_from_offline_reward():
    doc = yaml.safe_load((ROOT / P / "lab.yaml").read_bytes())
    readme = (ROOT / P / "README.md").read_text()
    link = "https://arxiv.org/html/2606.31031v3#S8"
    assert doc["source_review"]["version"] == "2606.31031v2"
    for content, heading in (
        (doc["sections"]["evidence"], "### 事前学習と強化学習は、別のログ比較で評価した"),
        (readme.split("### 本番での比較", 1)[1], "### 配信前の比較"),
    ):
        online, offline = content.split(heading, 1)
        assert "新作と既存作品、シリーズと映画" in online
        assert "どちらがどれだけ増減したかを示していない" in online
        assert link in online and link not in offline
        assert "同じ報酬予測モデル" in offline
        assert "新作と既存作品" not in offline
    overview = doc["sections"]["overview"]
    assert "試した5設定のうち最良の設定" in overview
    assert "表示する作品の内訳が変わりました" in overview
    assert "どちらがどれだけ増減したかは論文から分かりません" in overview
    assert "強化学習を使う版も、従来の候補生成も置き換える構成も含まれていません" in overview
