"""Keep the historical shelf comparison intact and mark what Target measured."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "research-data" / "shelf"
NOTE = "target-small-format-facings-2023-ja.md"


def test_target_facings_is_linked_separately():
    text = (ROOT / "README.md").read_text()
    assert text.count(f"]({NOTE})") == 1
    assert f"]({NOTE})" not in (ROOT / "shelf-allocation-evidence-2026-10-29.md").read_text()


def test_target_facings_evidence_keeps_three_results_separate():
    text = (ROOT / NOTE).read_text()
    pre, field = text.split("## 店では販売個数を測り", 1)
    field, sources = field.split("## 出典と確認した範囲", 1)
    assert "日平均で67個から60個に減る試算" in pre
    for token in ("小型店5店", "2カテゴリ、計10件", "合成対照法", "変更後30日間",
                  "約3%に当たる差", "販売個数に統計的に明確な差を確認できなかった"):
        assert token in field
    assert "粗利が実際に改善したと分かったわけではありません" in pre
    assert "MITのPDFは取得できなかった" in sources
    assert "元データからの再計算はしていません" in sources
