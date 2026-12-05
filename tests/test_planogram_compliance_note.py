"""Verify the scope and source boundaries of the retailer case note."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "research-data" / "shelf"
NOTE = "taiwan-seven-eleven-planogram-2025-ja.md"


def test_case_is_linked_without_adding_it_to_the_old_six_study_comparison():
    assert (ROOT / "README.md").read_text().count(f"]({NOTE})") == 1
    assert f"]({NOTE})" not in (ROOT / "shelf-allocation-evidence-2026-10-29.md").read_text()


def test_test_store_denominator_is_not_the_rollout_scope():
    text = (ROOT / NOTE).read_text()
    detect, field = text.split("## 店で使うなら", 1)
    for term in ("4店舗", "学習には3店舗", "残りの1店舗", "99.23%", "98.93%", "94.61%",
                 "93.02%", "64.93%", "73.36%", "最初から最後まで正しく判定する割合ではありません"):
        assert term in detect
    for term in ("7,000店超のネットワークを想定した設計", "稼働した店舗の一覧",
                 "売上や粗利に対する導入効果を測った結果でもありません",
                 "バックヤードの在庫や店全体の在庫とは区別", "著者の精度は再計算していません"):
        assert term in field
