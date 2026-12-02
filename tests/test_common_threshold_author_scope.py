from pathlib import Path
from hashlib import sha256
import pytest
import yaml
from common_threshold_author_scope import PATH, before_common_threshold_author, common_threshold_author_hash, receipt

ROOT = Path(__file__).resolve().parents[1]


def test_common_threshold_source_only_and_scope():
    raw = (ROOT / PATH).read_bytes()
    old = before_common_threshold_author(ROOT, PATH, raw)
    before, after = (yaml.safe_load(data) for data in (old, raw))
    before.pop('sections')
    sections = after.pop('sections')
    assert before == after
    overview = sections['overview']
    assert all(term in overview for term in ('約1.58倍', 'O(T³ log M)', '問い合わせの内部で確率を求める時間', '付録A', '最終期の保管費'))
    assert 'Lab' not in overview
    assert all(term in sections['results'] for term in ('96条件', '5条件', '実際の店舗の記録ではありません'))
    assert '二分探索' in sections['why_it_might_work']


def test_common_threshold_exact_receipt_rejects_unreviewed_bytes():
    raw = (ROOT / PATH).read_bytes()
    old = before_common_threshold_author(ROOT, PATH, raw)
    assert common_threshold_author_hash(ROOT, PATH, sha256(old).hexdigest(), 'sha256') == sha256(raw).hexdigest()
    assert common_threshold_author_hash(ROOT, PATH, receipt(ROOT)['before']['blob'], 'blob') == receipt(ROOT)['after']['blob']
    with pytest.raises(AssertionError):
        before_common_threshold_author(ROOT, PATH, raw + b'\n')
    with pytest.raises(AssertionError):
        common_threshold_author_hash(ROOT, PATH, '0' * 64, 'sha256')


def test_article_reachable_from_catalog_and_interactive_assets_are_unchanged(tmp_path):
    from paper_lab.build import build
    build(root=ROOT, site_dir=tmp_path)
    slug = 'inventory-common-threshold-history'
    assert f'href="papers/{slug}.html"' in (tmp_path / 'index.html').read_text()
    html = (tmp_path / 'papers' / f'{slug}.html').read_text()
    page = html.split('<section id="overview"', 1)[1].split('</section>', 1)[0]
    assert all(term in page for term in ('Segevは1種類', 'O(T³ log M)', '付録A', '最終期の保管費'))
    assert '小実験で仕組みを確かめる' in html
    assert '96条件' not in page
    for control in ('scenario', 'rho', 'leaf', 'mode', 'epsilon'):
        assert f'id="ict-{control}"' in html
    for name in ('lab.yaml', 'run.py', 'results.json', 'interactive.js', 'experiment.md', 'mapping.md', 'method.md', 'README.md'):
        assert (tmp_path / 'downloads' / slug / name).read_bytes() == (ROOT / 'papers' / slug / name).read_bytes()
