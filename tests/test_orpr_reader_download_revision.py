"""Keep ORPR's old downloads verifiable and distinguish the new teaching copy."""
from hashlib import sha256
from pathlib import Path

import pytest
from orpr_reader_download_revision import DOWNLOAD_PATHS, before_orpr_download, orpr_download_hash
from paper_result_overviews import before_paper_result_overview

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('path', sorted(DOWNLOAD_PATHS))
def test_download_revision_fails_closed(path):
    current = before_paper_result_overview(ROOT, path, (ROOT / path).read_bytes())
    old = before_orpr_download(ROOT, path, current)
    assert old != current
    assert orpr_download_hash(ROOT, path, sha256(old).hexdigest()) == sha256(current).hexdigest()
    with pytest.raises(AssertionError):
        before_orpr_download(ROOT, path, current + b'\n')
    with pytest.raises(AssertionError):
        orpr_download_hash(ROOT, path, sha256(current).hexdigest())


def test_downloads_do_not_equate_costs_or_assume_the_rl_policy_is_feasible():
    folder = (ROOT / sorted(DOWNLOAD_PATHS)[0]).parent
    m = (folder / 'method.md').read_text()
    r = (folder / 'mapping.md').read_text()
    assert '売り逃しの金額の上限は実売上の10%' in m
    assert '個数で決めた5つの上限' in m and '同じ売り逃し上限を守るとは限りません' in m
    assert all(v in r for v in ('3,491', '3,153', '3,000', '金額を伏せるためにこれらの値を加工',
                                '現場では売り逃しの費用を比較から外しました', '2025年9月', '前年9月'))


def test_catalog_article_and_downloads_preserve_primary_synthetic_boundary(tmp_path):
    from paper_lab.build import build
    from orpr_reader_download_revision import SLUG
    build(root=ROOT, site_dir=tmp_path)
    assert f'href="papers/{SLUG}.html"' in (tmp_path / 'index.html').read_text()
    article = (tmp_path / 'papers' / f'{SLUG}.html').read_text()
    assert '売り逃しの金額の上限は実売上の10%' in article
    assert '欠品している確率ではありません' in article
    assert '金額を伏せるためにこれらの値を加工' in article
    assert '現場では売り逃しの費用を比較から外しました' in article
    for slug in ('deepstock-policy-regularized-inventory-drl', 'sabreagent-design-time-inventory',
                 'invevolve-whitebox-inventory-evolution'):
        assert f'https://mixidota2.github.io/paper-lab/papers/{slug}.html' in (tmp_path / 'downloads' / SLUG / 'mapping.md').read_text()
        assert (tmp_path / 'papers' / f'{slug}.html').is_file()
    for name in ('method.md','mapping.md','lab.yaml','run.py','results.json'):
        assert (tmp_path / 'downloads' / SLUG / name).read_bytes() == (ROOT / 'papers' / SLUG / name).read_bytes()
