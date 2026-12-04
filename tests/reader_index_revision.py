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


OCT20_STOCKOUT_SECTION = '## 日本語で開ける10月20日の記録\n\n- [欠品で需要が見えない場合の発注](checks-2026-10-20-readable.md)：過去に用意した在庫量が分かるときの前提と、M5で在庫・潜在需要を作った評価を分けました。[当時の原文](checks-2026-10-20.md)も残しています。\n\n'.encode()


def before_oct20_stockout_section(current: bytes) -> bytes:
    assert current.count(OCT20_STOCKOUT_SECTION) == 1
    return current.replace(OCT20_STOCKOUT_SECTION, b"", 1)


OCT19_FORECAST_SECTION = '## 日本語で開ける10月19日の記録\n\n- [需要予測の論文が評価したこと](checks-2026-10-19-readable.md)：論文6本が予測・在庫・実運用のどれを評価したかと、EXAONEで公開された重みの範囲をまとめました。[当時の原文](checks-2026-10-19.md)も残しています。\n\n'.encode()


def before_oct19_forecast_section(current: bytes) -> bytes:
    assert current.count(OCT19_FORECAST_SECTION) == 1
    return current.replace(OCT19_FORECAST_SECTION, b"", 1)


OCT26_INVENTORY_ENTRY = '- [在庫配分と値引きの評価を読み分ける](2026-10-26-inventory-findings-readable.md)：倉庫の費用、販促の推定利益、惣菜売場の前後比較を区別しました。[当時の原文](2026-10-26-inventory-findings.md)も残しています。\n\n'.encode()


def before_oct26_inventory_entry(current: bytes) -> bytes:
    assert current.count(OCT26_INVENTORY_ENTRY) == 1
    return current.replace(OCT26_INVENTORY_ENTRY, b"", 1)


WRAPPED_S2_ENTRY = '- [青果売場の変更と、店舗・家庭の評価方法](wrapped-s2-review-2026-10-23-readable.md)：Vogelらが店舗の販売と家庭の購入をどう比べたかを、補足と本文から説明します。[当時の原文](wrapped-s2-review-2026-10-23.md)も残しています。\n\n'.encode()


def before_wrapped_s2_entry(current: bytes) -> bytes:
    assert current.count(WRAPPED_S2_ENTRY) == 1
    return current.replace(WRAPPED_S2_ENTRY, b"", 1)
