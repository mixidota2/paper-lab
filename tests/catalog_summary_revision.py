"""Apply only the review record for the three replaced article summaries."""
from hashlib import sha256
import json

from icegr_author_overview import before_icegr_author_overview, icegr_author_overview_hash
from gr4ad_author_overview import before_gr4ad_author_overview, gr4ad_author_overview_hash
from oxygenrec_author_overview import before_oxygenrec_author_overview, oxygenrec_author_overview_hash
from pinterest_author_overview import before_pinterest_author_overview, pinterest_author_overview_hash
from hasterad_author_overview_revision import before_hasterad_author_overview
from common_threshold_author_scope import before_common_threshold_author

SLUGS = ('assortment-observation-budget', 'deepstock-policy-regularized-inventory-drl', 'shelf-placement-options')
RETAIL_SLUGS = ('inventory-common-threshold-history','evaluation-choices-forecasting-leaderboard','hasterad-retail-substitution')
FIRST_PATHS = {f'papers/{s}/lab.yaml' for s in SLUGS}
RETAIL_PATHS = {f'papers/{s}/lab.yaml' for s in RETAIL_SLUGS}
SUPPLY_SLUGS = ('diff-projection-feasible-multi-echelon-inventory','invevolve-whitebox-inventory-evolution','isomorph-supply-chain-digital-twin')
SUPPLY_PATHS = {f'papers/{s}/lab.yaml' for s in SUPPLY_SLUGS}
DEMAND_SLUGS = ('exaone-demand-routed-tsfm','discounted-perishables-forecast')
DEMAND_PATHS = {f'papers/{s}/lab.yaml' for s in DEMAND_SLUGS}
THREE_RESULTS_SLUGS = ('deep-cross-division','harness-bench','forecast-critic')
THREE_RESULTS_PATHS = {f'papers/{s}/lab.yaml' for s in THREE_RESULTS_SLUGS}
RECOMMENDATION_SLUGS = ('oneranker-ads','rest-sequence-ranking','pinterest-causal-retrieval-shopping')
RECOMMENDATION_PATHS = {f'papers/{s}/lab.yaml' for s in RECOMMENDATION_SLUGS}
PATHS = FIRST_PATHS | RETAIL_PATHS | SUPPLY_PATHS | DEMAND_PATHS | THREE_RESULTS_PATHS | RECOMMENDATION_PATHS


def catalog_summary_rows(root):
    rows = json.loads((root/'tests/catalog_summary_receipt.json').read_text())
    retail = json.loads((root/'tests/catalog_summary_retail_receipt.json').read_text())
    assert rows.keys() == FIRST_PATHS and retail.keys() == RETAIL_PATHS
    assert rows.keys().isdisjoint(retail)
    supply = json.loads((root/'tests/catalog_summary_supply_receipt.json').read_text())
    assert supply.keys() == SUPPLY_PATHS and (rows.keys() | retail.keys()).isdisjoint(supply)
    demand = json.loads((root/'tests/catalog_summary_demand_receipt.json').read_text())
    assert demand.keys() == DEMAND_PATHS and (rows.keys() | retail.keys() | supply.keys()).isdisjoint(demand)
    prior = {**rows, **retail, **supply, **demand}
    result = json.loads((root/'tests/catalog_summary_three_results_receipt.json').read_text())
    assert result.keys() == THREE_RESULTS_PATHS and prior.keys().isdisjoint(result)
    earlier = {**prior, **result}
    recs = json.loads((root/'tests/catalog_summary_recommendation_receipt.json').read_text())
    assert recs.keys() == RECOMMENDATION_PATHS and earlier.keys().isdisjoint(recs)
    return {**earlier, **recs}


def catalog_summary_hash(root, path, expected, algorithm='sha256'):
    if path not in PATHS:
        expected = pinterest_author_overview_hash(root, path, expected, algorithm)
        expected = oxygenrec_author_overview_hash(root, path, expected, algorithm)
        expected = gr4ad_author_overview_hash(root, path, expected, algorithm)
        return icegr_author_overview_hash(root, path, expected, algorithm)
    row = catalog_summary_rows(root)[path]
    assert expected == row['before'][algorithm], path
    if 'later' in row:
        assert row['later']['before'] == row['after'], path
        return pinterest_author_overview_hash(root, path, row['later']['after'][algorithm], algorithm)
    return pinterest_author_overview_hash(root, path, row['after'][algorithm], algorithm)


def before_catalog_summary(root, path, current):
    current = before_icegr_author_overview(root, path, current)
    current = before_gr4ad_author_overview(root, path, current)
    current = before_oxygenrec_author_overview(root, path, current)
    current = before_pinterest_author_overview(root, path, current)
    current = before_common_threshold_author(root, path, current)
    current = before_hasterad_author_overview(root, path, current)
    if path not in PATHS:
        return current
    row = catalog_summary_rows(root)[path]
    if 'later' in row:
        later = row['later']
        assert later['before'] == row['after'], path
        assert sha256(current).hexdigest() == later['after']['sha256'], path
        changed_field = later['new'].encode()
        assert current.count(changed_field) == 1, path
        current = current.replace(changed_field, later['old'].encode(), 1)
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    original_field, final_field = row['old'].encode(), row['new'].encode()
    assert current.count(final_field) == 1, path
    previous = current.replace(final_field, original_field, 1)
    assert sha256(previous).hexdigest() == row['before']['sha256'], path
    return previous
