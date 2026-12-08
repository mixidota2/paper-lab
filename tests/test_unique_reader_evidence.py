import subprocess
from pathlib import Path

import pytest
import yaml

from prose_preservation import before_unique_reader_revision

ROOT = Path(__file__).resolve().parents[1]
SLUG = "unique-baidu-unified-retrieval-ranking"
BASE = "8298ca2308eb382e1fb03a607a274f6fa24d41de"


def test_unique_paper_summary_and_download_use_the_same_author_results():
    paper = ROOT / "papers" / SLUG
    doc = yaml.safe_load((paper / "lab.yaml").read_text())
    overview = doc["sections"]["overview"]
    readme = (paper / "README.md").read_text()
    assert overview == readme.split("\n\n", 1)[1].split("\n\n##", 1)[0]
    assert all(term in overview for term in (
        "上位50件", "UniGRF-HSTUが14.53%", "UNIQUEが15.10%",
        "旧方式の候補取得と1週間", "0.96%", "1.08%", "99パーセンタイルで89ミリ秒",
        "推薦画面全体の応答時間ではありません", "どの変更が実サービスの改善に寄与したかは分かりません",
    ))
    assert all(term not in overview for term in ("Lab", "run.py", "人工例"))
    evidence = doc["sections"]["evidence"]
    assert "候補プールの22.5%" in evidence
    assert "A/Bテストで新方式に割り付けた利用者の割合でも、最終画面の表示割合でもありません" in evidence
    assert "全動画を順位付け" in evidence
    chart = next(f for f in doc["teaching_figures"] if f["id"] == "flat-ablation")
    assert [b["value"] for b in chart["bars"]] == [.151, .1421, .1398, .1456, .1374]
    assert "コードごとに上位30件を推薦システムの後続処理に渡します" in (paper / "method.md").read_text()


def test_unique_prose_revision_preserves_verified_historical_bytes():
    for name in ("README.md", "lab.yaml", "mapping.md", "method.md"):
        path = f"papers/{SLUG}/{name}"
        raw = (ROOT / path).read_bytes()
        base = subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)
        assert raw != base
        assert before_unique_reader_revision(ROOT, path, raw) == base
        with pytest.raises(AssertionError):
            before_unique_reader_revision(ROOT, path, raw + b"\n")
    for name in ("results.json", "run.py"):
        path = f"papers/{SLUG}/{name}"
        assert (ROOT / path).read_bytes() == subprocess.check_output(
            ["git", "show", f"{BASE}:{path}"], cwd=ROOT
        )
