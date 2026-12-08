from pathlib import Path
import pytest
import yaml

from paper_lab.build import build
from autolr_author_scope import PATHS, SLUG, before_article, article_hash, ids

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('path', sorted(PATHS))
def test_exact_receipt(path):
    current = (ROOT / path).read_bytes()
    old = before_article(ROOT,path,current)
    for alg, expected in ids(old).items():
        assert article_hash(ROOT,path,expected,alg)==ids(current)[alg]
        with pytest.raises(AssertionError):
            article_hash(ROOT,path,ids(current)[alg],alg)
    with pytest.raises(AssertionError):
        before_article(ROOT,path,current+b'\n')


def test_article_conditions_and_downloads(tmp_path):
    p=f'papers/{SLUG}/lab.yaml'
    raw=(ROOT/p).read_bytes()
    a,b=map(yaml.safe_load,(before_article(ROOT,p,raw),raw))
    before,after=(x.pop('sections') for x in (a,b))
    assert a==b
    assert {k for k in before if before[k]!=after[k]} == {'overview','problem','executable_understanding','implementation'}
    link = f'[論文の概要と再実行の手順をダウンロード](../downloads/{SLUG}/README.md)'
    assert after['implementation'] == before['implementation'] + '\n\n' + link
    assert all(x in after['overview'] for x in ('1,586件','9件','4.7%','8.5%','3.82%','5.03%','誤採択率ではありません'))
    assert 'Lab' not in after['overview']
    build(root=ROOT,site_dir=tmp_path)
    assert f'href="papers/{SLUG}.html"' in (tmp_path/'index.html').read_text()
    html=(tmp_path/'papers'/f'{SLUG}.html').read_text()
    assert '開発用の基準コードに対する判断' in html and '本番A/Bテストへの移行率' in html
    for name in ('mapping.md','method.md','lab.yaml','run.py','results.json'):
        assert (tmp_path/'downloads'/SLUG/name).read_bytes() == (ROOT/'papers'/SLUG/name).read_bytes()
