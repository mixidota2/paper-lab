"""Recover the historical reader index after removing reviewed additions."""

OCT26_RECOMMENDATION_ENTRY = (
    "- [人物推薦・広告・素材検索](2026-10-26-fresh-rec-detail-readable.md)："
    "PAIRの候補検索、OneLatentの広告配信、LARAのログ分析を、実測した結果と推定・観測に分けて説明します。"
    "[当時の記録](2026-10-26-fresh-rec-detail.md)も残しています。\n\n"
).encode()


def before_oct26_recommendation_entry(current: bytes) -> bytes:
    assert current.count(OCT26_RECOMMENDATION_ENTRY) == 1
    return current.replace(OCT26_RECOMMENDATION_ENTRY, b"", 1)
