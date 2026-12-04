"""Recover the historical reader index after removing reviewed additions."""

OCT26_RECOMMENDATION_ENTRY = (
    "- [人物推薦・広告・素材検索](2026-10-26-fresh-rec-detail-readable.md)："
    "PAIRの候補検索、OneLatentの広告配信、LARAのログ分析を、実測した結果と推定・観測に分けて説明します。"
    "[当時の記録](2026-10-26-fresh-rec-detail.md)も残しています。\n\n"
).encode()


def before_oct26_recommendation_entry(current: bytes) -> bytes:
    assert current.count(OCT26_RECOMMENDATION_ENTRY) == 1
    return current.replace(OCT26_RECOMMENDATION_ENTRY, b"", 1)


OCT23_PROPHET_SECTION = '## 日本語で開ける10月23日の記録\n\n- [Prophetの出力を入力に使った売上予測](checks-2026-10-23-readable.md)：Alibabaと公開データの比較を分けました。公開データの検証で参照した売上は、10月のコード確認と11月の論文で分けて説明しています。[当時の原文](checks-2026-10-23.md)も残しています。\n\n'.encode()


def before_oct23_prophet_section(current: bytes) -> bytes:
    assert current.count(OCT23_PROPHET_SECTION) == 1
    prior = current.replace(OCT23_PROPHET_SECTION, b"", 1)
    return prior
