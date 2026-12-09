from pathlib import Path

import pytest
import yaml

from paper_lab.build import build
from trial_trace_author_overview import before_trial_trace_author_overview

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'trial-by-trace-evidence-boundaries'
PREFIX = f'papers/{SLUG}/'


def test_download_starts_with_the_paper_and_separates_the_lab(tmp_path):
    sources = {name: (ROOT / PREFIX / name).read_bytes() for name in ('README.md', 'lab.yaml')}
    data = yaml.safe_load(sources['lab.yaml'])
    overview = data['sections']['overview']
    before = yaml.safe_load(before_trial_trace_author_overview(ROOT, PREFIX + 'lab.yaml', sources['lab.yaml']))
    data['sections']['overview'] = before['sections']['overview']
    assert data == before
    doc = sources['README.md'].decode()
    _, body = doc.split('## 論文の概要\n\n', 1)
    summary, lab = body.split('\n\n## 画面で比べる\n\n', 1)
    assert summary == overview
    assert '64条件' in lab and '64条件' not in summary
    for name, source in sources.items():
        with pytest.raises(AssertionError):
            before_trial_trace_author_overview(ROOT, PREFIX + name, source + b'\n')
    site = tmp_path / 'site'
    build(root=ROOT, site_dir=site)
    html = (site / 'papers' / f'{SLUG}.html').read_text()
    assert '1,065件（全3,420件の31.1%）' in html
    assert '確認できた欠陥の件数とは限りません' in html
    for name, source in sources.items():
        assert (site / 'downloads' / SLUG / name).read_bytes() == source
