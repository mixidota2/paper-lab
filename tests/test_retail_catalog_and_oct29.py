from collections import Counter
from hashlib import sha256
from html import escape
from pathlib import Path

from common_threshold_author_scope import before_common_threshold_author
from hasterad_author_overview_revision import before_hasterad_author_overview
import re
import subprocess

import pytest
import yaml

from catalog_summary_revision import RETAIL_SLUGS, before_catalog_summary, catalog_summary_hash
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
BASE = '520a971bba1c374923649b19e607d83cba2c4eb3'


def previous(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT)


def test_retail_summaries_change_exactly_the_top_level_summary(tmp_path):
    site = tmp_path/'site'
    assert len(build(root=ROOT, site_dir=site)) == 122
    index = (site/'index.html').read_text()
    numbers = (
        ('最適方策の2倍から約1.58倍','累積需要の確率'),
        ('19手法', '625組', '16位', '同じ予測時点'),
        ('人工データ', '10.9%', '99.6%', '週次データ', '日次データ'),
    )
    for slug, phrases in zip(RETAIL_SLUGS, numbers, strict=True):
        path = f'papers/{slug}/lab.yaml'
        from paper_result_overviews import before_paper_result_overview
        live = (ROOT/path).read_bytes()
        new = before_paper_result_overview(ROOT, path, live)
        old = before_catalog_summary(ROOT, path, new)
        assert old == previous(path)
        reviewed = before_common_threshold_author(ROOT, path, new)
        reviewed = before_hasterad_author_overview(ROOT, path, reviewed)
        assert catalog_summary_hash(ROOT,path,sha256(old).hexdigest()) == sha256(reviewed).hexdigest()
        with pytest.raises(AssertionError):
            before_catalog_summary(ROOT,path,new+b'\n')
        a,b = map(yaml.safe_load,(old,reviewed))
        before,after = a.pop('summary'),b.pop('summary')
        assert before != after and a == b and all(x in after for x in phrases)
        assert 'Lab' not in after
        article = (site/'papers'/f'{slug}.html').read_text()
        assert f'<p class="summary">{escape(after)}</p>' in index
        assert f'<p class="lede">{escape(after)}</p>' in article
        assert (site/'downloads'/slug/'lab.yaml').read_bytes()==live
    for slug, phrases in zip(RETAIL_SLUGS, (
        ('第2期の予測が変わっても、第1期の比率は残す','需要木'),
        ('4社の実績とA・Bの予測を固定','誤差の小さい予測が入れ替わり'),
        ('二つのモデルで比べます','来店1回当たりに見込む粗利'),
    ), strict=True):
        h=(site/'papers'/f'{slug}.html').read_text()
        assert all(phrase in h for phrase in phrases), slug


def test_oct29_original_and_all_source_links_remain_available():
    directory = 'research-data/evidence-notes'
    source = f'{directory}/checks-2026-10-29.md'
    final = f'{directory}/checks-2026-10-29-readable.md'
    original = (ROOT/source).read_bytes()
    revised = (ROOT/final).read_bytes()
    assert original == previous(source)
    assert sha256(original).hexdigest() == '6243f728b0fc93049d6a4102b24285a26310e420197884e635a7b80ca7a77222'
    assert sha256(revised).hexdigest() == 'fbf48ff4441dfc265108dd56fdc200bff9f4ff17f13e13b6cdd0bf686ab32c0d'
    a,b=map(bytes.decode,(original,revised))
    urls=lambda x: Counter(re.findall(r'https?://[^\s)>]+',x))
    assert urls(a)==urls(b) and sum(urls(a).values())==19
    labels = ('FeatureArc', 'AutoVend', 'LCM-Promo', '書誌情報と要旨だけで確認した候補',
              'Spine', "Monitor Accuracy Isn't the Answer", 'AutoRSE')
    def headings(text):
        return tuple(h.split('：', 1)[0] for h in re.findall(r'^#{1,2} (.+)$', text, re.M)[1:])
    assert headings(a)==headings(b)==labels
    assert b.count('\n## ')==7
    assert '](checks-2026-10-29.md)' in b
    assert '273回のうち、69回' in b and '94.9%' in b and '72.9%' in b
    assert '各試行ではH200を1台使い、上限を12時間とした' in b
