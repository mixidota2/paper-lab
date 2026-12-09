from pathlib import Path

import pytest
import yaml

from paper_lab.build import build
from unirec_author_overview import before_unirec_author_overview

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'unirec-chain-of-attribute'
PREFIX = f'papers/{SLUG}/'


def test_author_overview_keeps_log_and_online_comparisons_separate(tmp_path):
    src = {name: (ROOT / PREFIX / name).read_bytes() for name in ('README.md', 'lab.yaml')}
    original = yaml.safe_load(before_unirec_author_overview(ROOT, PREFIX + 'lab.yaml', src['lab.yaml']))
    edited = yaml.safe_load(src['lab.yaml'])
    overview = edited['sections']['overview']
    edited['sections']['overview'] = original['sections']['overview']
    assert edited == original
    _, readme = src['README.md'].decode().split('## 論文の概要\n\n', 1)
    assert readme.startswith(overview + '\n\n')
    assert all(word not in overview for word in ('Lab', '人工データ', 'results.json'))
    _, log, online = overview.split('\n\n')
    log_facts = ('メイン画面の9日分のログ', '上位50候補に入る割合', 'OneRec-V2の43.8%',
                 'カテゴリを予測しない場合は45.8%', '中分類と小分類を先に予測した場合は53.7%')
    online_facts = ('各群に利用者トラフィックの20%', '従来の多段推薦', 'クリック率が5.37%',
                    '注文数が4.76%', '取引総額が5.60%', '試験期間とランディングページ単独のクリック率の記載がありません',
                    'カテゴリを先に予測する変更だけで注文が増えたかは分かりません')
    for name, data in src.items():
        with pytest.raises(AssertionError):
            before_unirec_author_overview(ROOT, PREFIX + name, data + b'\n')
    site = tmp_path / 'site'
    build(root=ROOT, site_dir=site)
    html = (site / 'papers' / f'{SLUG}.html').read_text()
    assert all(phrase in log and phrase in html for phrase in log_facts)
    assert all(phrase in online and phrase in html for phrase in online_facts)
    for name, data in src.items():
        assert (site / 'downloads' / SLUG / name).read_bytes() == data
