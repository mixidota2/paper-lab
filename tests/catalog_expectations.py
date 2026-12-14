"""Pinned main catalog: new articles must retain every existing Lab."""
import ast
import json
from pathlib import Path

WRAPPED = 'wrapped-produce-placement-controlled-trial'
REUSEGR = 'query-prefix-reuse'
RETAIL_GRAIN = 'retail-forecast-decision-grain'
SERIES_CV = 'series-wise-validation'
HASTERAD = 'hasterad-retail-substitution'
TRIAL_TRACE = 'trial-by-trace-evidence-boundaries'
ASSORTMENT = 'assortment-observation-budget'
INVENTORY_CT = 'inventory-common-threshold-history'
FEATUREARC = 'featurearc-inherited-defects-chain-gates'
DELETION = 'trajectory-deletion-prefix-cost'
TRACE = 'trace-verifier-brittleness'
EPISEM = 'episem-missing-evidence-recovery'
CURRENT = json.loads(Path(__file__).with_name('main_105_catalog.json').read_text())
assert CURRENT['base'] == 'b249cf98c1460c08ed584cba9900fb0aa0815646'
assert len(CURRENT['ids']) == len(set(CURRENT['ids'])) == 105
BASE = json.loads(Path(__file__).with_name('main_104_catalog.json').read_text())
EXISTING = frozenset(BASE['ids'])
assert BASE['base'] == '38e98ef18dde9a88c14cd12a79827084187eff6c'
assert len(BASE['ids']) == len(EXISTING) == 104
assert WRAPPED in EXISTING
assert TRACE not in EXISTING


def assert_catalog(ids):
    actual = list(ids)
    assert len(actual) == len(set(actual)) == 126
    assert set(CURRENT['ids']) == EXISTING | {TRACE}
    assert set(actual) == set(CURRENT['ids']) | {EPISEM, DELETION, FEATUREARC, INVENTORY_CT, ASSORTMENT, TRIAL_TRACE, REUSEGR, RETAIL_GRAIN, SERIES_CV, HASTERAD, 'deep-cross-division', 'ono-inventory-forecast-selection', 'discounted-perishables-forecast', 'ahe-beta-receipt', 'stockout-data-debt', 'bitemporal-inventory-replay', 'stockout-substitution-likelihood', 'stockout-label-policy-sales', 'freshretailnet-demand-recovery', 'netflix-recommendation-concentration', 'fafe-goyal-multilocation-newsvendor'}, 'Existing main Labs must remain when adding a paper'


def update_review_runner_124_to_125(source):
    """Replay only the catalog counts; keep the historical browser logic exact."""
    source = ast.unparse(ast.parse(source))
    for old, new, count in (
        ("Prepared 124-Lab review.", "Prepared 125-Lab review.", 1),
        ("len(pages) == 124", "len(pages) == 125", 1),
        ("Expected all 124 pages", "Expected all 125 pages", 1),
        ("'pages': 124", "'pages': 125", 1),
        ("locator('[data-paper]').count() == 124", "locator('[data-paper]').count() == 125", 2),
        ("locator('[data-paper]:visible').count() == 124", "locator('[data-paper]:visible').count() == 125", 2),
        ("124件のLab ／ 3件のテーマガイド", "125件のLab ／ 3件のテーマガイド", 1),
    ):
        assert source.count(old) == count, old
        source = source.replace(old, new)
    return source

def update_review_runner_125_to_126(source):
    """Replay only explicit catalog-count textual edits from the prior review runner."""
    source = ast.unparse(ast.parse(source))
    for old, new, count in (
        ("Prepared 125-Lab review.", "Prepared 126-Lab review.", 1),
        ("len(pages) == 125", "len(pages) == 126", 1),
        ("Expected all 125 pages", "Expected all 126 pages", 1),
        ("'pages': 125", "'pages': 126", 1),
        ("locator('[data-paper]').count() == 125", "locator('[data-paper]').count() == 126", 2),
        ("locator('[data-paper]:visible').count() == 125", "locator('[data-paper]:visible').count() == 126", 2),
        ("125件のLab ／ 3件のテーマガイド", "126件のLab ／ 3件のテーマガイド", 1),
    ):
        assert source.count(old) == count, old
        source = source.replace(old, new)
    return source
