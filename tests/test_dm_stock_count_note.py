"""Keep the physical audit, policy comparison, and proposed use distinct."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "research-data" / "shelf"
NOTE = "dm-stock-count-priorities-2023-ja.md"


def test_count_priority_note_is_related_evidence_not_a_shelf_intervention():
    index = (ROOT / "README.md").read_text()
    row, = (line for line in index.splitlines() if f"]({NOTE})" in line)
    assert "棚割りの変更ではなく" in row
    assert NOTE not in (ROOT / "shelf-allocation-evidence-2026-10-29.md").read_text()


def test_count_priority_note_separates_denominators_and_field_limits():
    text = (ROOT / NOTE).read_text()
    overview, rest = text.split("## 著者らが数えたもの", 1)
    for item in ("## 概要", "10店舗、500品目", "4%だけ", "42.19%", "38.67%",
                 "無作為に選んだ場合の8倍", "両手法の差は明確ではありませんでした",
                 "売上や粗利がどう変わるかは測っていません"):
        assert item in overview
    details, proposal = rest.split("## 別の店舗で比較するなら", 1)
    assert "Labの提案" not in overview + details
    for item in ("2017年春", "バックヤード", "帳簿在庫が正の商品だけを選ぶ決まりではありません",
                 "評価データに含まれるこの種の欠品を分母", "食い違い全体の8.66%",
                 "帳簿在庫が少ない順に数える方法です", "すでに日々の点検対象"):
        assert item in details
    for item in ("Labの提案", "確認100件あたり", "候補全体から無作為",
                 "https://doi.org/10.1287/msom.2022.1119"):
        assert item in proposal
