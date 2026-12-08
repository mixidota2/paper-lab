import json
from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]


def test_guides_keep_paper_results_separate_and_replay_exact_downloads(tmp_path):
    site = tmp_path / 'site'
    build(ROOT, site_dir=site)
    for slug, author, toy in [
        ('understanding-sids-isd', ('32.2%', '0.0295から0.0387', '0.0866から0.0745'),
         ('9件中3件', '9件中5件', '直接比べられません')),
        ('autolr-dashen', ('1,586件', '4.7%と8.5%', '3.82%と5.03%', '誤採択率は求められません'),
         ('200試行', '8回', '測り直したAUCではありません')),
    ]:
        dl = site / 'downloads' / slug
        raw = (dl / 'README.md').read_bytes()
        assert raw == (ROOT / 'papers' / slug / 'README.md').read_bytes()
        paper, example = raw.decode().split('## Labの人工例')
        assert all(t in paper for t in author)
        assert all(t in example for t in toy)
        assert f'href="../downloads/{slug}/README.md"' in (site / 'papers' / f'{slug}.html').read_text()
        isolated = tmp_path / slug
        isolated.mkdir()
        run = isolated / 'run.py'
        run.write_bytes((dl / 'run.py').read_bytes())
        subprocess.run([sys.executable, str(run)], cwd=isolated, check=True, timeout=30, capture_output=True)
        result = (isolated / 'results.json').read_bytes()
        assert result == (dl / 'results.json').read_bytes()
        runs = json.loads(result)['experiments']
        if slug == 'autolr-dashen':
            assert [v['runs_with_false_keep'] for v in runs[0]['metrics'].values()] == [200,8]
        else:
            result = runs[1]['metrics']
            assert [round(result[k]['remaining_target_rate'][-1] * 9) for k in ('通常beam','ISD型の両段階','逆順位の支援')] == [3,5,0]
