"""Keep the benchmark ranking distinct from the same-model input comparison."""
from pathlib import Path

import pytest
import yaml

from prose_preservation import before_t0_author_overview, T0_AUTHOR_OVERVIEW_PATHS

ROOT = Path(__file__).resolve().parents[1]


def test_main_ranking_and_input_comparison_are_separate_and_match_download():
    raw = {path.rsplit('/', 1)[1]: (ROOT / path).read_bytes()
           for path in T0_AUTHOR_OVERVIEW_PATHS}
    prefix = 'papers/t0-tsfm-forecasting-with-context/'
    revised = yaml.safe_load(raw['lab.yaml'])
    prior = yaml.safe_load(before_t0_author_overview(ROOT, prefix + 'lab.yaml', raw['lab.yaml']))
    overview = revised['sections'].pop('overview')
    prior['sections'].pop('overview')
    revised_summary = revised.pop('summary')
    prior.pop('summary')
    assert revised == prior

    model, ranking, input_comparison = overview.split('\n\n')
    assert all(s in model for s in ('Meyerら', 't0-alpha', 't0-beta', '分位点'))
    assert all(s in ranking for s in ('t0-beta', '100課題', '3位', '46.7%', 'TimesFM-3.0', '48.7%'))
    assert all(s in input_comparison for s in ('t0-alphaの重みを固定', '30課題', '36.7%', '43.0%',
                                               '6.3ポイント', '19課題', '11課題',
                                               '43%減りました', '2%未満', '欠品や在庫費用'))
    assert 'Lab' not in overview
    assert '## 論文の概要\n\n' + overview + '\n\n' in raw['README.md'].decode()
    assert revised_summary + '\n\n## 論文の概要' in raw['README.md'].decode()


@pytest.mark.parametrize('path', sorted(T0_AUTHOR_OVERVIEW_PATHS))
def test_no_unreviewed_content_can_enter_history(path):
    raw = (ROOT / path).read_bytes()
    old = before_t0_author_overview(ROOT, path, raw)
    assert raw != old
    for changed in (raw + b'\n', old):
        with pytest.raises(AssertionError):
            before_t0_author_overview(ROOT, path, changed)
