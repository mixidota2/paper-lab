from pathlib import Path

import pytest
import yaml

from ahe_author_overview import before_ahe_author_overview, ahe_author_overview_hash, identities
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'ahe-beta-receipt'
P = f'papers/{SLUG}/'


def test_author_overview_restores_existing_sources_and_matches_download(tmp_path):
    src = {name: (ROOT / (P + name)).read_bytes() for name in ('README.md', 'lab.yaml')}
    prior = {name: before_ahe_author_overview(ROOT, P + name, data)
            for name, data in src.items()}
    for name, data in prior.items():
        assert ahe_author_overview_hash(ROOT, P + name, identities(data)['blob'], 'blob') == identities(src[name])['blob']
        with pytest.raises(AssertionError):
            before_ahe_author_overview(ROOT, P + name, src[name] + b'\n')
    actual = yaml.safe_load(src['lab.yaml'])
    old = yaml.safe_load(prior['lab.yaml'])
    text = actual['sections']['overview']
    actual['sections']['overview'] = old['sections']['overview']
    assert actual == old
    _, readme = src['README.md'].decode().split('## 論文の概要\n\n', 1)
    summary, instructions = readme.split('\n\n## 教材で確かめること\n\n', 1)
    assert summary == text
    assert instructions == prior['README.md'].decode().split('\n\n', 1)[1]
    assert 'Lab' not in text and '教材' not in text
    comparisons = ('改良に使わなかった38課題', '1回ずつ解く評価を3回', '21.9%から33.3%', '40.8%減',
                   '改良に使ったトークンは、この削減率に含みません', '137件', '34件',
                   '改良後の方式以外も含みます', '有効な48組', '31組', '7組', '10組',
                   '実運用の成績や個々の修正の効果は測っていません')
    site = tmp_path / 'site'
    build(root=ROOT, site_dir=site)
    html = (site / 'papers' / f'{SLUG}.html').read_text()
    assert all(phrase in text and phrase in html for phrase in comparisons)
    for name, data in src.items():
        assert (site / 'downloads' / SLUG / name).read_bytes() == data
