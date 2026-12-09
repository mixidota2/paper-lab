"""Check exact terminal probabilities and the new teaching page."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'stockout-substitution-likelihood'


def test_replay_uses_exact_counts_and_keeps_author_metrics_out_of_frames(tmp_path):
    p = ROOT / 'papers' / SLUG
    shutil.copyfile(p / 'run.py', tmp_path / 'run.py')
    subprocess.run([sys.executable, '-S', 'run.py'], cwd=tmp_path, check=True)
    raw = (tmp_path / 'results.json').read_bytes()
    assert raw == (p / 'results.json').read_bytes()
    data = json.loads(raw)
    assert data['validation'] == {'scenarios': 1120, 'terminal_states': 15400}
    frames = data['explorer']['frames']
    assert [f['value'] for f in frames] == list(range(1, 7))
    assert frames[1]['exact'] == ['1/3', '2/9']
    assert frames[1]['bars'][0]['value'] == 33.3333
    assert frames[1]['bars'][1]['value'] == 22.2222
    assert frames[0]['exact'] == ['0', '0']


def test_rendered_page_and_downloads_separate_the_paper_and_lab(tmp_path):
    site = tmp_path / 'site'
    build(root=ROOT, site_dir=site)
    html = (site / 'papers' / f'{SLUG}.html').read_text()
    start = html.index('<section id="overview"')
    end = html.index('</section>', start)
    overview = html[start:end]
    assert all(v in overview for v in ('100商品', '500期間', '1,000人', '50%', '0.0860', '0.5686', '0.0279', '500人', '25%', '0.2577', '0.2210', 'データ10回分', '選ばれやすさの比'))
    assert overview.index('来客数を伏せる') < overview.index('0.0860') < overview.index('同じデータ') < overview.index('0.0279')
    evidence = html.split('<section id="evidence"', 1)[1].split('</section>', 1)[0]
    assert all(v in evidence for v in ('0.0288', '0.0362', '0.2596', '0.2557', '12件中4件', '0.2577', '0.2210', '平均来客数の真値', '#S6.SS2', '#S6.SS3'))
    readme = (ROOT / 'papers' / SLUG / 'README.md').read_text()
    author_summary = readme.split('## 著者は何を調べたか\n\n', 1)[1].split('\n\n## Labでは', 1)[0]
    from html import escape
    assert all(escape(p, quote=False) in overview for p in author_summary.split('\n\n'))
    assert '実店舗の発注や売上が改善するかまでは調べていません' in overview
    assert '1/3' not in overview and 'Labでは' not in overview
    data = json.loads(re.search(r'data-results>(.*?)</script>', html).group(1))
    assert data['default'] == 1 and data['frames'][1]['exact'] == ['1/3', '2/9']
    assert 'data-interactive="explorer"' in html and '33.3333' in html and '22.2222' in html
    for name in ('README.md', 'method.md', 'mapping.md', 'lab.yaml', 'run.py', 'results.json'):
        assert (site / 'downloads' / SLUG / name).read_bytes() == (ROOT / 'papers' / SLUG / name).read_bytes()


def test_downloaded_method_and_mapping_explain_different_parts():
    from math import factorial, prod

    p = ROOT / 'papers' / SLUG
    method = (p / 'method.md').read_text()
    mapping = (p / 'mapping.md').read_text()
    # Original paper, Example 3.4. Same observed count valid for 1,680 orders.
    orders = factorial(8) // prod(factorial(i) for i in (2, 1, 2, 3))
    assert f'{orders:,}通り' in method
    assert '計算上の変数' in method and '最も大きな確率' in method
    # Map the Lab's two independent calculations, not the original estimator.
    assert all(x in mapping for x in ('`eq8`', '`by_arrivals`', '1,120条件', '15,400通り', '1/3、候補を固定すると2/9'))
    assert '商品の重みを推定する処理は実装していません' in mapping
    assert '来客数が分かる場合の販売数の確率まで' in mapping
    assert '同じ人工データで、来客数を伏せた提案手法の推定誤差は0.0860、来客数を渡した場合は0.0279' in mapping
    assert 'この件数には、起こる確率が0の組も含まれます' in mapping
    assert '15,400' not in method and '1,680' not in mapping
