"""Do not publish guide links to absent Labs or to a missing companion guide."""
from html.parser import HTMLParser
from pathlib import Path
import shutil
from urllib.parse import unquote, urlsplit

import pytest

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SHELF_IDS = (
    'storewide-shelf-decomposition',
    'assortment-replenishment-hard-constraints',
    'shelf-placement-options',
)
LAYOUT_ID = 'whole-foods-shelf'
LAYOUT_GUIDE = 'store-layout-fixed-counts'


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == 'a' and (href := dict(attrs).get('href')):
            self.links.append(href)


def local_paths(page):
    for link in Links(page.read_text()).links:
        url = urlsplit(link)
        if not (url.scheme or url.netloc) and url.path and not url.path.startswith('/'):
            yield page.parent / unquote(url.path)


@pytest.mark.parametrize(('with_whole_foods', 'with_layout_source', 'show_guides'),
                         [(False, True, False), (True, False, False), (True, True, True)])
def test_real_partial_build_with_mutually_linked_shelf_guides(
    tmp_path, with_whole_foods, with_layout_source, show_guides
):
    root = tmp_path / 'repo'
    papers, guides = root / 'papers', root / 'guides'
    papers.mkdir(parents=True)
    guides.mkdir()
    for slug in SHELF_IDS + ((LAYOUT_ID,) if with_whole_foods else ()):
        shutil.copytree(ROOT / 'papers' / slug, papers / slug)
    shutil.copy2(ROOT / 'papers/_toy_common.py', papers / '_toy_common.py')
    for stem in ['shelf-decisions'] + ([LAYOUT_GUIDE] if with_layout_source else []):
        shutil.copy2(ROOT / 'guides' / f'{stem}.md', guides / f'{stem}.md')
    assert len(build(root=root)) == 3 + int(with_whole_foods)
    site = root / 'site'
    guide_pages = sorted((site / 'guides').glob('*.html'))
    assert {page.stem for page in guide_pages} == (
        {'index', 'shelf-decisions', LAYOUT_GUIDE} if show_guides else set()
    )
    landing = site / 'index.html'
    assert ('guides/index.html' in Links(landing.read_text()).links) == show_guides
    for page in (site / 'papers').glob('*.html'):
        assert ('../guides/shelf-decisions.html' in Links(page.read_text()).links) == show_guides
    for page in guide_pages:
        assert all(path.is_file() for path in local_paths(page)), page
