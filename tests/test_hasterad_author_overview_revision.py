from pathlib import Path

import pytest
import yaml

from hasterad_author_overview_revision import HASTERAD_PATH, before_hasterad_author_overview

from paper_result_overviews import before_paper_result_overview

ROOT = Path(__file__).resolve().parents[1]


def test_hasterad_paper_only_overview_distinguishes_field_observation_and_simulations():
    current = before_paper_result_overview(ROOT, HASTERAD_PATH, (ROOT / HASTERAD_PATH).read_bytes())
    prior = before_hasterad_author_overview(ROOT, HASTERAD_PATH, current)
    old, new = map(yaml.safe_load, (prior, current))
    overview = new['sections'].pop('overview')
    old['sections'].pop('overview')
    assert old == new
    data, test = overview.split('\n\n')[1:]
    assert all(term in data for term in ('195商品', '100回', '54店舗', '確認できません'))
    assert all(term in test for term in ('54店舗', '9.8%', '17.8%', '99.6%', '10.9%', '人工データ'))
    assert '実店舗で品ぞろえを変更した効果ではありません' in test
    assert 'Lab' not in overview and 'A1' not in overview
    with pytest.raises(AssertionError):
        before_hasterad_author_overview(ROOT, HASTERAD_PATH, current+b'\n')
