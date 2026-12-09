from pathlib import Path

import pytest
import yaml

from linkedin_author_overview import before_linkedin_author_overview
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'linkedin-prediction-to-incrementality'
PREFIX = f'papers/{SLUG}/'


def test_linkedin_paper_overview_keeps_simulations_and_live_trial_separate(tmp_path):
    files = {name: (ROOT / PREFIX / name).read_bytes() for name in ('lab.yaml', 'README.md')}
    prior_yaml = before_linkedin_author_overview(ROOT, PREFIX + 'lab.yaml', files['lab.yaml'])
    prior_readme = before_linkedin_author_overview(ROOT, PREFIX + 'README.md', files['README.md'])
    current, previous = map(yaml.safe_load, (files['lab.yaml'], prior_yaml))
    overview = current['sections'].pop('overview')
    old = previous['sections'].pop('overview')
    assert current == previous
    assert files['README.md'].decode().replace(overview, old, 1) == prior_readme.decode()
    _, sim, live = overview.split('\n\n')
    assert all(word in sim for word in ('公開された推薦ログ', '0.46ドル', '0.39ドル', '約50回', '本番で得た利益ではありません'))
    assert all(word in live for word in ('無作為', '8週間', '7.20%', '0.31〜14.09%', '配信方式全体'))
    assert '7.20%' not in sim and '0.46ドル' not in live
    assert '架空の4人' not in overview
    site = tmp_path / 'site'
    build(ROOT, site_dir=site)
    article = (site / 'papers' / f'{SLUG}.html').read_text()
    overview_html = article.split('<section id="overview"', 1)[1].split('</section>', 1)[0]
    assert overview_html.index('0.46ドル') < overview_html.index('7.20%')
    assert '架空の4人' not in overview_html
    assert 'https://arxiv.org/html/2608.10182v1#S4' in overview_html
    for name, raw in files.items():
        assert (site / 'downloads' / SLUG / name).read_bytes() == raw
        with pytest.raises(AssertionError):
            before_linkedin_author_overview(ROOT, PREFIX + name, raw + b'\n')
