from pathlib import Path
import pytest
import yaml

from paper_lab.build import build
from featurearc_article_scope import PATHS, SLUG, before_article as prior_author_article, article_hash, ids
from featurearc_remaining_prose import before_remaining

ROOT = Path(__file__).resolve().parents[1]


def before_article(root, path, raw):
    return prior_author_article(root, path, before_remaining(root, path, raw))


@pytest.mark.parametrize('path', sorted(PATHS))
def test_records_are_strict(path):
    current = (ROOT / path).read_bytes()
    old = before_article(ROOT, path, current)
    assert current != old
    for alg, expected in ids(old).items():
        assert article_hash(ROOT, path, expected, alg) == ids(before_remaining(ROOT, path, current))[alg]
        with pytest.raises(AssertionError):
            article_hash(ROOT, path, ids(before_remaining(ROOT, path, current))[alg], alg)
    with pytest.raises(AssertionError):
        before_article(ROOT, path, current + b'\n')


def test_only_public_author_overview_and_readme_lead(tmp_path):
    path = f'papers/{SLUG}/lab.yaml'
    raw = (ROOT / path).read_bytes()
    old,new = (yaml.safe_load(data) for data in (before_article(ROOT,path,raw),before_remaining(ROOT,path,raw)))
    old['sections'].pop('overview')
    overview = new['sections'].pop('overview')
    assert old == new
    assert all(s in overview for s in ('73課題','263段階','62.7%','28.5%','273回','69回','不合格だった後続段階の72.9%','効果を測った結果ではありません'))
    assert 'Lab' not in overview
    path = f'papers/{SLUG}/README.md'
    readme = (ROOT / path).read_bytes()
    marker = '## 配布ファイル'.encode()
    assert before_article(ROOT,path,readme).split(marker,1)[1] == before_remaining(ROOT,path,readme).split(marker,1)[1]
    site = tmp_path / 'site'
    assert len(build(root=ROOT,site_dir=site)) == 123
    assert f'href="papers/{SLUG}.html"' in (site/'index.html').read_text()
    page = (site/'papers'/f'{SLUG}.html').read_text()
    assert '不合格だった後続段階の72.9%' in page
    for name in ('README.md','lab.yaml','experiment.md','run.py','results.json','interactive.js'):
        assert (site/'downloads'/SLUG/name).read_bytes() == (ROOT/'papers'/SLUG/name).read_bytes()
