from pathlib import Path

import pytest
import yaml

from dcdn_author_overview import before_dcdn_author_overview, dcdn_author_overview_hash, identities
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'deep-cross-division'
P = f'papers/{SLUG}/'


def test_written_overview_matches_download_and_preserves_other_sections(tmp_path):
    src = {name: (ROOT / (P + name)).read_bytes() for name in ('README.md', 'lab.yaml')}
    restored = {name: before_dcdn_author_overview(ROOT, P + name, data)
                for name, data in src.items()}
    for name, prior in restored.items():
        assert dcdn_author_overview_hash(ROOT, P + name, identities(prior)['blob'], 'blob') == identities(src[name])['blob']
        with pytest.raises(AssertionError):
            before_dcdn_author_overview(ROOT, P + name, src[name] + b'\n')
    actual = yaml.safe_load(src['lab.yaml'])
    old = yaml.safe_load(restored['lab.yaml'])
    text = actual['sections']['overview']
    actual['sections']['overview'] = old['sections']['overview']
    assert actual == old
    readme = src['README.md'].decode()
    assert readme.split('## 論文の概要\n\n', 1)[1].split('\n\n## 画面で積と比を比べる', 1)[0] == text
    assert readme.split('## 画面で積と比を比べる\n', 1)[1] == restored['README.md'].decode().split('\n\n', 1)[1].removeprefix(
        'DCDNはクリック数と表示数のような二つの数から、比を含む特徴の組み合わせを学ぶモデルです。')
    assert 'このLab' not in text and '教材' not in text
    comparisons = ('ログ6日分', '続く1日分', '0.5152', '0.5629', '同じ利用セッション', '無作為に割り付け',
                   '14日間', '40.1%', '0.33%', '3.25%', '16.26%', '42.4%', '10.5%', 'モデルと入力を一緒に変えた')
    for phrase in comparisons:
        assert phrase in text
    site = tmp_path / 'site'
    build(root=ROOT, site_dir=site)
    html = (site / 'papers' / f'{SLUG}.html').read_text()
    assert all(phrase in html for phrase in comparisons)
    for name, data in src.items():
        assert (site / 'downloads' / SLUG / name).read_bytes() == data
