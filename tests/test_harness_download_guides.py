from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]


def test_harness_download_guides_separate_the_paper_and_replay_exact_results(tmp_path):
    site = tmp_path / 'site'
    build(ROOT, site_dir=site)
    for slug, author, toy in [
        ('agenttether-repair', ('83件', '最大3回', '39件', '49件'), ('処理5', '処理3', '実際のモデル')),
        ('harness-bench', ('106課題と8モデル', '23.8ポイント', '条件が違います'), ('24件', '36件', '48件', '12件')),
        ('harness-r1', ('44.3%', '53.6%', '9.3ポイント'), ('20課題', '4件', '16件', '未知の故障')),
        ('multi-harness-rl', ('0.25ポイント', '−0.48から+1.02', '2.14%から9.27%'), ('4件', '8件', '0件', 'モデルは更新していない')),
    ]:
        dl = site / 'downloads' / slug
        guide = (dl / 'README.md').read_bytes()
        assert guide == (ROOT / 'papers' / slug / 'README.md').read_bytes()
        paper, lab = guide.decode().split('## Labの人工例')
        assert all(t in paper for t in author)
        assert all(t in lab for t in toy)
        assert f'href="../downloads/{slug}/README.md"' in (site / 'papers' / f'{slug}.html').read_text()
        folder = tmp_path / 'r' / slug
        folder.mkdir(parents=True)
        run = folder / 'run.py'
        run.write_bytes((dl / 'run.py').read_bytes())
        if slug == 'harness-bench':
            helper = site / 'downloads/_toy_common.py'
            (folder.parent / helper.name).write_bytes(helper.read_bytes())
        subprocess.run([sys.executable, '-I', '-S', str(run)], cwd=folder, check=True, timeout=30, capture_output=True)
        expected = (dl / 'results.json').read_bytes()
        assert (folder / 'results.json').read_bytes() == expected
