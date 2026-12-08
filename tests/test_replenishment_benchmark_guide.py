from hashlib import sha256
from pathlib import Path

from paper_lab.build import build
from prose_preservation import before_replenishment_benchmark_guide

ROOT = Path(__file__).resolve().parents[1]
GUIDE = 'guides/forecast-to-replenishment.md'


def test_vn2_guide_keeps_tuned_baseline_separate_and_links_to_evidence(tmp_path):
    raw = (ROOT / GUIDE).read_bytes()
    previous = before_replenishment_benchmark_guide(ROOT, GUIDE, raw)
    assert sha256(previous).hexdigest() == 'ecc23cfc6155d634b4c33fd3c1e515efd348b29fe463dde8f4b9e6c910bc0fbe'
    assert '主催者の事後試算' not in previous.decode()
    text = raw.decode()
    section = text.split('### 基準の発注量を調整してから比べる', 1)[1].split('### ', 1)[0]
    assert all(token in section for token in (
        '第3〜8週', '599組', '正式な採点結果ではない',
        '4週間分を確保する公式の基準方式 | 4,334ユーロ',
        '3.5週間分に変えた主催者の事後試算 | 約3,900ユーロ',
        '優勝方式の費用が13.2%低かったのは、4週間分を確保する基準方式との比較',
        '設定を固定してから別の期間で採点',
        '期間末に残った在庫をどう扱うか',
        'https://supchains.com/vn2-inventory-competition/',
    ))
    assert round(100 * (4334 - 3763) / 4334, 1) == 13.2
    build(ROOT, site_dir=tmp_path)
    rendered = (tmp_path / 'guides' / 'forecast-to-replenishment.html').read_text()
    assert '../papers/vn2-stockout-catboost.html#evidence' in rendered
    assert '約3,900ユーロ' in rendered and '分析担当者は基準方式と新方式' in rendered
