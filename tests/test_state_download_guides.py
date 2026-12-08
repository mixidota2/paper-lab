import json
from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]


def test_guides_keep_paper_results_separate_and_replay_state_examples(tmp_path):
    site = tmp_path / 'site'
    build(ROOT, site_dir=site)
    for slug, author, toy in [
        ('revise-recovery', ('15,939回', '43.6%', '5.9%', '単一プロセス'),
         ('6個', '3個', '応答時間も測っていません')),
        ('execution-state-unlearning', ('80%', '32%', '重みを変える方法ではありません'),
         ('8回目', '5回更新', '辞書全体が一致')),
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
        subprocess.run([sys.executable, '-I', '-S', str(run)], cwd=isolated, check=True, timeout=30, capture_output=True)
        result = (isolated / 'results.json').read_bytes()
        assert result == (dl / 'results.json').read_bytes()
        j = json.loads(result)
        if slug == 'revise-recovery':
            assert sorted(v['calls'] for v in j['experiments'][0]['metrics'].values()) == [3, 6, 6]
        else:
            assert j['experiments'][0]['metrics']['選択的再実行']['recomputed_steps'] == 5
