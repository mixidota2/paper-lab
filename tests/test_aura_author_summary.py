from pathlib import Path

import yaml

from paper_lab.build import build
from paper_result_overviews import before_paper_result_overview

ROOT = Path(__file__).resolve().parents[1]
SLUG = "aura-disney-agentic-rec-diagnosis"
P = ROOT / "papers" / SLUG


def test_aura_distinguishes_rubric_scores_from_ranking_and_toy(tmp_path):
    rel = f"papers/{SLUG}/lab.yaml"
    raw = (P / "lab.yaml").read_bytes()
    prior = yaml.safe_load(before_paper_result_overview(ROOT, rel, raw))
    current = yaml.safe_load(raw)
    prior['sections'].pop('overview')
    overview = current['sections'].pop('overview')
    assert current == prior
    readme = (P/'README.md').read_text()
    summary = readme.split('## 論文の概要',1)[1].split('## 人工例の実行方法',1)[0]
    for x in (overview, summary):
        assert all(k in x for k in ('25項目','15から23','17から24','1,911件','±0.1%','順位付けを改善しませんでした'))
        assert '人工例' not in x and 'run.py' not in x
    assert '本番では確認していません' in overview
    assert '参照' in readme.split('## Labで確かめた範囲',1)[1]
    build(ROOT, site_dir=tmp_path)
    assert '基準を満たした項目はサービスAで15から23' in (tmp_path/'papers'/f'{SLUG}.html').read_text()
    assert (tmp_path/'downloads'/SLUG/'README.md').read_text() == readme
