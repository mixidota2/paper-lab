"""Paper outcomes and historical guards stay distinct in the published summaries."""
from hashlib import sha256
from pathlib import Path

import pytest
import yaml

from pushdualgen_author_overview import before_pushdualgen_author_overview, pushdualgen_author_overview_hash
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    'pushdualgen-kuaishou': (
        '上位20件', '独立に生成した20個', '42.2%', '36.6%', '15%を二群に等分',
        '14日間', '64.46%', '69.94%', '0.053%', '0.033%', '8.50%', '37.70%',
        '有効再生の具体的な判定条件', '説明文を通知に表示することだけの効果'
    ),
}


def test_author_summaries_keep_evidence_and_downloads(tmp_path):
    build(ROOT, site_dir=tmp_path)
    index = (tmp_path / 'index.html').read_text()
    for slug, tokens in CASES.items():
        yaml_path = f'papers/{slug}/lab.yaml'
        readme_path = f'papers/{slug}/README.md'
        lab, readme = ((ROOT / name).read_bytes() for name in (yaml_path, readme_path))
        for path, raw in ((yaml_path, lab), (readme_path, readme)):
            prior = before_pushdualgen_author_overview(ROOT, path, raw)
            assert pushdualgen_author_overview_hash(ROOT, path, sha256(prior).hexdigest(), 'sha256') == sha256(raw).hexdigest()
            with pytest.raises(AssertionError):
                before_pushdualgen_author_overview(ROOT, path, raw + b'\n')
        now = yaml.safe_load(lab)
        old = yaml.safe_load(before_pushdualgen_author_overview(ROOT, yaml_path, lab))
        overview = now['sections'].pop('overview')
        prev_overview = old['sections'].pop('overview')
        card = now.pop('summary')
        assert card != old.pop('summary') and now == old
        assert all(x in card for x in ('従来方式', '64.46%', '69.94%', '0.053%', '0.033%'))
        assert overview != prev_overview and all(x in overview for x in tokens)
        assert 'Lab' not in overview and '人工例' not in overview
        assert readme.decode().count(overview) == 1
        old_readme = before_pushdualgen_author_overview(ROOT, readme_path, readme).decode()
        assert readme.decode().replace(overview, prev_overview) == old_readme
        html = (tmp_path / 'papers' / f'{slug}.html').read_text()
        section = html.split('<section id="overview"', 1)[1].split('</section>', 1)[0]
        assert all(p in section for p in overview.split('\n\n'))
        assert card in index
        assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == readme
        assert (tmp_path / 'downloads' / slug / 'lab.yaml').read_bytes() == lab
