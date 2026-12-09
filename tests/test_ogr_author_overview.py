from pathlib import Path

import pytest
import yaml

from ogr_author_overview import before_ogr_author_overview
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'ogr-once-generated-ranked'
PREFIX = f'papers/{SLUG}/'


def test_overview_separates_measured_ranking_online_views_and_theoretical_depth(tmp_path):
    sources = {name: (ROOT / PREFIX / name).read_bytes() for name in ('README.md', 'lab.yaml')}
    lab = yaml.safe_load(sources['lab.yaml'])
    prior = yaml.safe_load(before_ogr_author_overview(ROOT, PREFIX + 'lab.yaml', sources['lab.yaml']))
    overview = lab['sections']['overview']
    lab['sections']['overview'] = prior['sections']['overview']
    assert lab == prior
    _, ranking, online, depth = overview.split('\n\n')
    assert all(v in ranking for v in ('末尾5件', 'Seq2Slateの0.0427', 'OGRは0.0633', 'PRMの0.1024', 'OGRは0.1303'))
    assert all(v in online for v in ('本番トラフィックの3%', '1週間', '有効視聴が1.120%', '信頼区間'))
    assert all(v in depth for v in ('20段と9段', '約2.2倍はこの段数の比', '測定結果ではありません'))
    assert 'Lab' not in overview
    _, readme = sources['README.md'].decode().split('## 論文の概要\n\n', 1)
    assert readme.startswith(overview + '\n\n')
    site = tmp_path / 'site'
    build(root=ROOT, site_dir=site)
    render = (site / 'papers' / f'{SLUG}.html').read_text()
    assert all(v in render for v in ('Seq2Slateの0.0427', '有効視聴が1.120%', '約2.2倍はこの段数の比'))
    for name, data in sources.items():
        assert (site / 'downloads' / SLUG / name).read_bytes() == data
        with pytest.raises(AssertionError):
            before_ogr_author_overview(ROOT, PREFIX + name, data + b'\n')
