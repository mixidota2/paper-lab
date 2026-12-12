from pathlib import Path
import pytest
import yaml

from paper_lab.build import build
from sabreagent_author_method_revision import PATHS, SLUG, before_method, identity, method_hash

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('path', sorted(PATHS))
def test_strict_article_transition(path):
    current = (ROOT / path).read_bytes()
    previous = before_method(ROOT, path, current)
    assert current != previous
    for alg, expected in identity(previous).items():
        assert method_hash(ROOT, path, expected, alg) == identity(current)[alg]
    with pytest.raises(AssertionError):
        before_method(ROOT, path, current + b'\n')


def test_article_scope_and_generated_downloads(tmp_path):
    article = ROOT / 'papers' / SLUG
    path = article / 'lab.yaml'
    baseline, revised = (yaml.safe_load(raw) for raw in (
        before_method(ROOT, path.relative_to(ROOT).as_posix(), path.read_bytes()), path.read_bytes()))
    first, second = (lab['sections'].pop('overview') for lab in (baseline, revised))
    assert baseline == revised and first != second
    assert all(v in second for v in ('1,320事例','0.6311','0.5380','0.6180','0.0138','テスト事例'))
    assert 'Lab' not in second
    method = (article / 'method.md').read_text()
    assert all(s in method for s in ('不足量の符号を残し','納期0でも κ=1','差は5個','差は2個','近似の中での最適値','Labはκを使う計算を再現していません'))
    site = tmp_path / 'site'
    assert len(build(root=ROOT, site_dir=site)) == 125
    assert f'href="papers/{SLUG}.html"' in (site / 'index.html').read_text()
    html = (site / 'papers' / f'{SLUG}.html').read_text()
    assert '近似の中での最適値' in html and '次の期は実行しません' in html
    for name in ('README.md', 'method.md', 'mapping.md', 'lab.yaml', 'run.py','results.json'):
        assert (site / 'downloads' / SLUG / name).read_bytes() == (article / name).read_bytes()
