from fractions import Fraction as F
from pathlib import Path

import pytest
import yaml

from prose_preservation import before_netflix_propensity_example


ROOT = Path(__file__).resolve().parents[1]
ARTICLE = 'papers/netflix-counterfactual-observability/lab.yaml'


def estimates(rows, floor=F(0)):
    numerators = [F(0), F(0)]
    denominators = [F(0), F(0)]
    for observed_p, counts, positives in rows:
        assert 0 < observed_p < 1
        p = min(1 - floor, max(floor, observed_p))
        for arm, probability in enumerate((p, 1 - p)):
            numerators[arm] += positives[arm] / probability
            denominators[arm] += counts[arm] / probability
    return tuple(num / den for num, den in zip(numerators, denominators))


def test_propensity_example_matches_table_and_exact_arithmetic():
    body = yaml.safe_load((ROOT / ARTICLE).read_bytes())['sections']['executable_understanding']
    assert '| ふだんは枠が選ばれにくい | 10% | 1件（1件） | 9件（0件） |' in body
    assert '| 半分の確率で枠を選ぶ | 50% | 45件（9件） | 45件（9件） |' in body
    low = (F(1, 10), (1, 9), (1, 0))
    usual = (F(1, 2), (45, 45), (9, 9))
    rows = (low, usual)
    assert F(10, 46) - F(9, 54) == F(7, 138)
    assert f'{100 * float(F(7, 138)):.2f}ポイント' in body
    assert estimates(rows) == (F(28, 100), F(18, 100))
    assert '表示側は28%、非表示側は18%' in body
    assert estimates(((low[0], low[1], (0, 0)), usual)) == (F(18, 100), F(18, 100))
    clipped = estimates(rows, floor=F(1, 5))
    assert clipped[0] - clipped[1] == F(11, 171)
    assert f'{100 * float(F(11, 171)):.2f}ポイント' in body


def test_example_preserves_all_other_article_sections():
    data = (ROOT / ARTICLE).read_bytes()
    current = yaml.safe_load(data)
    prior = yaml.safe_load(before_netflix_propensity_example(ROOT, ARTICLE, data))
    current_body = current['sections'].pop('executable_understanding')
    prior_body = prior['sections'].pop('executable_understanding')
    assert current_body.startswith(prior_body)
    assert current == prior
    with pytest.raises(AssertionError):
        before_netflix_propensity_example(ROOT, ARTICLE, data + b'\n')
