from hashlib import sha256
from html import escape
from pathlib import Path
import subprocess

import pytest
import yaml

from catalog_summary_revision import SUPPLY_SLUGS, before_catalog_summary, catalog_summary_hash
from paper_lab.build import build
from paper_result_overviews import before_paper_result_overview
from reader_index_revision import before_oct20_stockout_section, before_oct23_prophet_section, before_oct26_recommendation_entry, before_oct19_forecast_section, before_oct26_inventory_entry, before_wrapped_s2_entry

ROOT = Path(__file__).resolve().parents[1]
BASE = '9c57de8d4db356bf385f3b25daa1e16f5bd50d75'


def previous(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT)


def test_supply_summaries_change_exactly_the_top_level_summary(tmp_path):
    site = tmp_path/'site'
    assert len(build(root=ROOT, site_dir=site)) == 125
    index = (site/'index.html').read_text()
    numbers = (
        ('改訂版の14品目', '基本設定で0.9%', '容量を減らした設定で1.8%', '実際の工場'),
        ('30件中25件', '30件中20件', '販売記録から需要を推定', '実店舗で発注'),
        ('人工の物流網', '6つの予測モデル', 'PatchTST', 'Moirai', '補充ルールの優劣'),
    )
    for slug, phrases in zip(SUPPLY_SLUGS, numbers, strict=True):
        path = f'papers/{slug}/lab.yaml'
        live = (ROOT/path).read_bytes()
        new = before_paper_result_overview(ROOT, path, live)
        old = before_catalog_summary(ROOT, path, new)
        assert old == previous(path)
        assert catalog_summary_hash(ROOT,path,sha256(old).hexdigest()) == sha256(new).hexdigest()
        with pytest.raises(AssertionError):
            before_catalog_summary(ROOT,path,new+b'\n')
        a,b = map(yaml.safe_load,(old,new))
        before,after = a.pop('summary'),b.pop('summary')
        assert before != after and a == b and all(x in after for x in phrases)
        assert 'Lab' not in after
        article = (site/'papers'/f'{slug}.html').read_text()
        assert f'<p class="summary">{escape(after)}</p>' in index
        assert f'<p class="lede">{escape(after)}</p>' in article
        assert (site/'downloads'/slug/'lab.yaml').read_bytes()==live
    for slug, phrases in zip(SUPPLY_SLUGS, (
        ('Labでは2製品の目標', '目標を両側へ少し動かして求めた値と照合'),
        ('平均費用は下がりましたが', '信頼下限で判定すると'),
        ('同じ需要が続いても', '輸送容量', '未充足の注文'),
    ), strict=True):
        h=(site/'papers'/f'{slug}.html').read_text()
        assert all(phrase in h for phrase in phrases), slug



EVIDENCE_INDEX = 'research-data/evidence-notes/README.md'


def before_oct29_reader_index(current):
    current = before_oct26_recommendation_entry(before_oct23_prophet_section(before_oct20_stockout_section(before_oct19_forecast_section(before_oct26_inventory_entry(before_wrapped_s2_entry(current))))))
    assert sha256(current).hexdigest() == '36561f5adf44b34ff95c3972b392496a43178f78160be025b1ac44f88a2eb289'
    after = current.decode()
    a = '日本語版は当時の文章を読みやすくしたもので、後から一次資料を調べ直した結果ではありません。'
    b = '日本語版は当時の記録を読みやすくしたものです。書き直す際に原著と照合した箇所があれば、各記録に明記しています。'
    opening = '## 日本語で開ける10月29日の記録'
    closing = '## 間違えやすい数値の補足'
    start, end = after.index(opening), after.index(closing)
    prior = (after[:start] + after[end:]).replace(b,a,1).encode()
    assert sha256(prior).hexdigest() == 'cb305d82c6197d1bdacd74b2c9d49947b3cd4601eb1171b91732c6627b30e70a'
    return prior


def test_evidence_index_links_to_both_october_29_documents():
    path = EVIDENCE_INDEX
    current = (ROOT/path).read_bytes()
    assert before_oct29_reader_index(current) == previous(path)
    with pytest.raises(AssertionError):
        before_oct29_reader_index(current+b'\n')
    after = current.decode()
    start = after.index('## 日本語で開ける10月29日の記録')
    end = after.index('## 間違えやすい数値の補足')
    for n in ('checks-2026-10-29-readable.md','checks-2026-10-29.md'):
        assert after[start:end].count(f']({n})') == 1
        target = Path(path).parent/n
        assert (ROOT/target).read_bytes() == previous(target)
