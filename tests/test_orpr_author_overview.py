from pathlib import Path

import pytest
import yaml

from orpr_author_overview import before_orpr_author_overview
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'orpr-or-guided-pretrain-reinforce-inventory'
PREFIX = f'papers/{SLUG}/'


def test_orpr_distinguishes_simulated_cost_and_the_two_operational_comparisons(tmp_path):
    papers = {n: (ROOT / PREFIX / n).read_bytes() for n in ('README.md', 'lab.yaml')}
    data = yaml.safe_load(papers['lab.yaml'])
    old = yaml.safe_load(before_orpr_author_overview(ROOT, PREFIX + 'lab.yaml', papers['lab.yaml']))
    overview = data['sections']['overview']
    toy = data['sections']['executable_understanding']
    assert toy in papers['README.md'].decode()
    assert 'ほかの候補の平均報酬を引きます' in toy and 'すべての報酬に同じ定数' in toy
    data['sections']['overview'] = old['sections']['overview']
    data['sections']['executable_understanding'] = old['sections']['executable_understanding']
    review = data['source_review'].copy()
    assert review['checked'] == '2026-12-10' and review['review_version'] == 'v2'
    assert review['review_url'] == 'https://arxiv.org/html/2512.19001v2'
    for key in ('checked', 'scope', 'review_url', 'review_version'):
        data['source_review'].pop(key)
    assert '著者の実験を再現したわけではありません' in review['scope']
    assert data == old
    _, offline, same_month, previous_year = overview.split('\n\n')
    assert all(s in offline for s in ('5,319商品', '需要予測をそろえて', '3,491', '3,153', '3,000', '手本にした方式より高く'))
    assert all(s in same_month for s in ('331商品で30日間', '無作為には振り分けず', '5.27日', '29.95%', '売り逃しの損失を測っていません'))
    assert all(s in previous_year for s in ('前年の同じ9月', '3.70%', '22.05%', '18.35ポイント', '費用が前年より減った結果ではなく'))
    assert '画面' not in overview and 'Lab' not in overview
    readme = papers['README.md'].decode()
    assert readme.split('## 論文の概要\n\n', 1)[1].startswith(overview + '\n\n')
    site = tmp_path / 'site'
    build(root=ROOT, site_dir=site)
    html = (site / 'papers' / f'{SLUG}.html').read_text()
    assert '一次資料の確認：2026-12-10' in html and review['scope'] in html
    assert all(s in html for s in ('18.35ポイント', '29.95%', '手本にした方式より高く'))
    for name, raw in papers.items():
        assert (site / 'downloads' / SLUG / name).read_bytes() == raw
        with pytest.raises(AssertionError):
            before_orpr_author_overview(ROOT, PREFIX + name, raw + b'\n')
