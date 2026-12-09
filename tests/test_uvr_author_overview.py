from pathlib import Path

import pytest
import yaml

from paper_lab.build import build
from uvr_author_overview import before_uvr_author_overview

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'uvr-wolt-trial-reorder'
PREFIX = f'papers/{SLUG}/'


def test_author_summary_around_orders_should_precede_the_toy(tmp_path):
    src = {name: (ROOT / PREFIX / name).read_bytes() for name in ('README.md', 'lab.yaml')}
    data = yaml.safe_load(src['lab.yaml'])
    old = yaml.safe_load(before_uvr_author_overview(ROOT, PREFIX + 'lab.yaml', src['lab.yaml']))
    overview = data['sections']['overview']
    data['sections']['overview'] = old['sections']['overview']
    assert data == old
    _, rest = src['README.md'].decode().split('## 論文の概要\n\n', 1)
    assert rest.startswith(overview + '\n\n')
    assert '## 論文の概要' not in rest
    assert '## 実行方法とコードの読み方' in rest
    assert '合成' not in overview
    _, v1, v2, v3 = overview.split('\n\n')
    assert all(x in v1 for x in ('主要10カ国', '従来方式と2週間', '5.5%', '0.16%', '何%減ったかは示していません'))
    assert all(x in v2 for x in ('V1と2週間', '0.45%', '6カ国中5カ国', '再注文した回数が減ったという結果ではありません'))
    assert all(x in v3 for x in ('全稼働国で3週間', '飲食店向けV2と小売向けの旧方式', '小売の店への初回注文の指標は1.31%', '広告売上は0.43%', '共有した効果だけを測った結果ではありません'))
    site = tmp_path / 'site'
    build(root=ROOT, site_dir=site)
    rendered = (site / 'papers' / f'{SLUG}.html').read_text()
    assert all(x in rendered for x in ('0.16%', '6カ国中5カ国', '広告売上は0.43%'))
    for name, raw in src.items():
        assert (site / 'downloads' / SLUG / name).read_bytes() == raw
        with pytest.raises(AssertionError):
            before_uvr_author_overview(ROOT, PREFIX + name, raw + b'\n')
