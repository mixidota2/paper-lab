"""Restore exact prior text for historical checks without permitting unrelated edits."""
from hashlib import sha1, sha256
import json

from generation_author_overview import before_generation_author_overview, generation_author_overview_hash
from stockout_sales_units import before_stockout_sales_units, stockout_sales_units_hash
from igpo_author_overview import before_igpo_author_overview, igpo_author_overview_hash
from apollo_author_overview import before_apollo_author_overview, apollo_author_overview_hash
from music_experiment_overlap import before_overlap, overlap_hash
from deepstock_traffic_author_overviews import (
    before_deepstock_traffic_author_overview, deepstock_traffic_author_overview_hash,
)
from dcdn_author_overview import before_dcdn_author_overview, dcdn_author_overview_hash
from ahe_author_overview import before_ahe_author_overview, ahe_author_overview_hash
from unirec_author_overview import before_unirec_author_overview, unirec_author_overview_hash
from trial_trace_author_overview import before_trial_trace_author_overview, trial_trace_author_overview_hash
from ogr_author_overview import before_ogr_author_overview, ogr_author_overview_hash
from uvr_author_overview import before_uvr_author_overview, uvr_author_overview_hash
from linkedin_author_overview import before_linkedin_author_overview, linkedin_author_overview_hash
from orpr_author_overview import before_orpr_author_overview, orpr_author_overview_hash

ONERANKER_PATHS = {f"papers/oneranker-ads/{name}" for name in ("lab.yaml", "README.md")}
SHELF_READER_PATHS = {
    f"papers/shelf-placement-options/{name}" for name in ("lab.yaml", "README.md")
}

PATHS = ONERANKER_PATHS | {
    "papers/retailbench-long-horizon-store-agents/method.md",
    "papers/trace-verifier-brittleness/README.md",
    "papers/walmart-demand-transfer/lab.yaml",
    "papers/sidinspector-mapping-diagnostics/method.md",
    "papers/sidinspector-mapping-diagnostics/README.md",
    "papers/case-against-generation-retrieval/README.md",
    "papers/inventory-common-threshold-history/README.md",
    "papers/stockout-data-debt/README.md",
    "papers/stockout-label-policy-sales/README.md",
    "papers/hasterad-retail-substitution/README.md",
    "papers/genpage-netflix-homepage/README.md",
    "papers/genpage-netflix-homepage/lab.yaml",
    "papers/aura-disney-agentic-rec-diagnosis/README.md",
    "papers/aura-disney-agentic-rec-diagnosis/lab.yaml",
    "papers/recevolve-autonomous-rec/README.md",
    "papers/recevolve-autonomous-rec/lab.yaml",
    "papers/retail-forecast-decision-grain/README.md",
    "papers/series-wise-validation/README.md",
    "papers/reasoncast-agentic-demand-forecasting/README.md",
    "papers/reasoncast-agentic-demand-forecasting/lab.yaml",
    "papers/assortment-observation-budget/README.md",
    "papers/discounted-perishables-forecast/README.md",
    "papers/bitemporal-inventory-replay/README.md",
    "papers/retailbench-long-horizon-store-agents/lab.yaml",
    "papers/retailbench-long-horizon-store-agents/README.md",
    "papers/auto-recsys-harness/lab.yaml",
    "papers/auto-recsys-harness/README.md",
    "papers/or-transformer-joint-replenishment/lab.yaml",
    "papers/or-transformer-joint-replenishment/README.md",
    "papers/switch-hurdle-intermittent-demand/lab.yaml",
    "papers/switch-hurdle-intermittent-demand/README.md",
    "papers/shelf-placement-options/lab.yaml",
    "papers/wrapped-produce-placement-controlled-trial/lab.yaml",
    "papers/wrapped-produce-placement-controlled-trial/README.md",
    "papers/assortment-replenishment-hard-constraints/lab.yaml",
    "papers/assortment-replenishment-hard-constraints/README.md",
    "papers/storewide-shelf-decomposition/lab.yaml",
    "papers/storewide-shelf-decomposition/README.md",
    "papers/deepstock-policy-regularized-inventory-drl/lab.yaml",
    "papers/deepstock-policy-regularized-inventory-drl/README.md",
    "papers/dream-taobao-agentic-control/lab.yaml",
    "papers/dream-taobao-agentic-control/README.md",
    "papers/invevolve-whitebox-inventory-evolution/lab.yaml",
    "papers/invevolve-whitebox-inventory-evolution/README.md",
    "papers/intervention-paradox/lab.yaml",
    "papers/intervention-paradox/README.md",
    "papers/otto-gbdt-vs-dnn-ltr/lab.yaml",
    "papers/ra-dfl-risk-aware-decision-focused-inventory/lab.yaml",
    "papers/ra-dfl-risk-aware-decision-focused-inventory/README.md",
    "papers/univa-commercial-sid-gar/lab.yaml",
    "papers/univa-commercial-sid-gar/README.md",
    "papers/flashtrie-gpu-beam/lab.yaml",
    "papers/flashtrie-gpu-beam/README.md",
    "papers/query-prefix-reuse/lab.yaml",
    "papers/query-prefix-reuse/README.md",
    "papers/sona-yandex-music/lab.yaml",
    "papers/sona-yandex-music/README.md",
    "papers/evopilot-verify-dont-trust-autoresearch/lab.yaml",
    "papers/evopilot-verify-dont-trust-autoresearch/README.md",
    'papers/unipinrec/lab.yaml',
    'papers/unipinrec/README.md',
    'papers/lige-gr-meta-listwise/lab.yaml',
    'papers/lige-gr-meta-listwise/README.md',

    'papers/agentx-kuaishou/lab.yaml',
    'papers/agentx-kuaishou/README.md',
    'papers/stockout-label-policy-sales/method.md',
    'papers/accuracy-not-service-intermittent-demand/mapping.md',
    'papers/discounted-perishables-forecast/mapping.md',
    'papers/constrained-deep-inventory-fbsde/mapping.md',
    'papers/stockout-substitution-likelihood/mapping.md',
    'papers/stockout-label-policy-sales/mapping.md',
    'papers/stockout-label-policy-sales/lab.yaml',
    'papers/sim2real-policy-conditioned-inbound-forecast/mapping.md',
    'papers/scope-coupled-supply-chain-policies/mapping.md',
    'papers/stockout-data-debt/mapping.md',
    'papers/orpr-or-guided-pretrain-reinforce-inventory/mapping.md',
    'papers/deepstock-policy-regularized-inventory-drl/mapping.md',
    'papers/bitemporal-inventory-replay/mapping.md',
    'papers/diff-projection-feasible-multi-echelon-inventory/mapping.md',
    'papers/sabreagent-design-time-inventory/mapping.md',
    'papers/diff-projection-feasible-multi-echelon-inventory/lab.yaml',
    'papers/diff-projection-feasible-multi-echelon-inventory/README.md',
    'papers/shelf-placement-options/README.md',
    'papers/orpr-or-guided-pretrain-reinforce-inventory/lab.yaml',
    'papers/orpr-or-guided-pretrain-reinforce-inventory/README.md',
    'papers/vn2-stockout-catboost/lab.yaml',
    'papers/isomorph-supply-chain-digital-twin/README.md',
    'papers/isomorph-supply-chain-digital-twin/lab.yaml',
    'papers/zalando-sales-event-pricing-forecast-optimize/README.md',
    'papers/zalando-sales-event-pricing-forecast-optimize/lab.yaml',
    'papers/angle-tencent-one-step-retrieval/README.md',
    'papers/angle-tencent-one-step-retrieval/lab.yaml',
    'papers/glide-spotify-sid/lab.yaml',
    'papers/exaone-demand-routed-tsfm/README.md',
    'papers/exaone-demand-routed-tsfm/lab.yaml',
    'papers/youtube-music-llm-rationales-discovery/lab.yaml',
    'papers/youtube-music-llm-rationales-discovery/README.md',
    'papers/discounted-perishables-forecast/lab.yaml',
    'papers/stockout-data-debt/lab.yaml',
    'papers/whole-foods-shelf/lab.yaml',
    'papers/onetrans-v2-cascade-unification/lab.yaml',
    'papers/onetrans-v2-cascade-unification/README.md',
    'papers/ono-inventory-forecast-selection/lab.yaml',
    'papers/ono-inventory-forecast-selection/README.md',
    'papers/hasterad-retail-substitution/lab.yaml',
    'papers/apollopfn/lab.yaml',
    'papers/contextual-deconvolution/lab.yaml',
    'papers/forecast-critic/lab.yaml',
    'papers/beyond-scalar-dsi-watchtime/lab.yaml',
    'papers/beyond-scalar-dsi-watchtime/README.md',
    'papers/rest-sequence-ranking/lab.yaml',
    'papers/evaluation-choices-forecasting-leaderboard/lab.yaml',
    'papers/evaluation-choices-forecasting-leaderboard/README.md',
    'papers/scope-coupled-supply-chain-policies/lab.yaml',
    'papers/scope-coupled-supply-chain-policies/README.md',
    'papers/proximal-residual-value-inventory-placement/lab.yaml',
    'papers/proximal-residual-value-inventory-placement/README.md',
    'papers/sim2real-policy-conditioned-inbound-forecast/lab.yaml',
    'papers/sim2real-policy-conditioned-inbound-forecast/README.md',
    'papers/igpo-huawei-inventory-grounded-search/lab.yaml',
    'papers/igpo-huawei-inventory-grounded-search/README.md',
}


def records(root):
    result = json.loads((root / 'tests/paper_result_overviews.json').read_text())
    assert result.keys() == PATHS - ONERANKER_PATHS
    oneranker = json.loads((root / 'tests/oneranker_author_overview.json').read_text())
    assert oneranker.keys() == ONERANKER_PATHS
    return {**result, **oneranker}


def ids(raw):
    return {'sha256': sha256(raw).hexdigest(),
            'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}


def shelf_reader_receipt(root, path):
    rows = json.loads((root / 'tests/shelf_placement_reader_revision.json').read_text())
    assert rows.keys() == SHELF_READER_PATHS
    row = rows[path]
    historical = records(root)[path]
    assert row['before'] == historical.get('later', historical)['after'], path
    return row


def before_shelf_reader_revision(root, path, raw):
    if path not in SHELF_READER_PATHS:
        return raw
    row = shelf_reader_receipt(root, path)
    assert ids(raw) == row['after'], path
    new = row['new'].encode()
    assert raw.count(new) == 1, path
    prior = raw.replace(new, row['old'].encode(), 1)
    assert ids(prior) == row['before'], path
    return prior


READER_SUMMARY_PAPERS = frozenset(('stockout-data-debt', 'zalando-sales-event-pricing-forecast-optimize',
                                  'evaluation-choices-forecasting-leaderboard'))

def before_reader_summary(root, path, raw):
    if path not in {f'papers/{slug}/{name}' for slug in READER_SUMMARY_PAPERS
                    for name in ('README.md', 'lab.yaml')}:
        return raw
    record = records(root)[path]
    followup = record['reader_followup']
    assert followup['before'] == record.get('later', record)['after'], path
    assert ids(raw) == followup['after'], path
    for change in reversed(followup['changes']):
        new = change['new'].encode()
        assert raw.count(new) == 1, path
        raw = raw.replace(new, change['old'].encode(), 1)
    assert ids(raw) == followup['before'], path
    return raw



BITEMPORAL_AUTHOR_PATHS = frozenset(
    f'papers/bitemporal-inventory-replay/{name}' for name in ('README.md', 'lab.yaml')
)


def bitemporal_author_record(root, path):
    rows = json.loads((root / 'tests/bitemporal_author_overview.json').read_text())
    assert rows.keys() == BITEMPORAL_AUTHOR_PATHS
    return rows[path]


def before_bitemporal_author_overview(root, path, raw):
    if path not in BITEMPORAL_AUTHOR_PATHS:
        return raw
    row = bitemporal_author_record(root, path)
    assert ids(raw) == row['after'], path
    new = row['new'].encode()
    assert raw.count(new) == 1, path
    raw = raw.replace(new, row['old'].encode(), 1)
    assert ids(raw) == row['before'], path
    return raw


def bitemporal_author_overview_hash(root, path, expected, algorithm):
    if path not in BITEMPORAL_AUTHOR_PATHS:
        return expected
    row = bitemporal_author_record(root, path)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_paper_result_overview(root, path, raw):
    from prose_preservation import before_wholefoods_paper_simulation_scope
    raw = before_wholefoods_paper_simulation_scope(root, path, raw)
    from accuracy_reader_19 import before_accuracy_reader_19
    raw = before_accuracy_reader_19(root, path, raw)
    from prose_preservation import before_accuracy_service_scope
    raw = before_accuracy_service_scope(root, path, raw)
    from proximal_cost_comparators import before_proximal_cost_comparators
    raw = before_proximal_cost_comparators(root, path, raw)
    from vn2_diagram_08 import before_vn2_diagram_08
    raw = before_vn2_diagram_08(root, path, raw)
    from stockout_reader_07 import before_stockout_reader_07
    raw = before_stockout_reader_07(root, path, raw)
    from ono_inventory_reader_03 import before_ono_inventory_reader_03
    raw = before_ono_inventory_reader_03(root, path, raw)
    from scope_planning_reader import before_scope_planning_reader
    raw = before_scope_planning_reader(root, path, raw)
    from contextual_accuracy_cost import before_contextual_accuracy_cost
    raw = before_contextual_accuracy_cost(root, path, raw)
    from forecast_critic_reader_09 import before_forecast_critic_reader_09
    from exaone_retail_reader import before_exaone_retail_reader
    from retail_grain_v3_decisions import before_retail_grain_v3
    raw = before_retail_grain_v3(root, path, raw)
    raw = before_exaone_retail_reader(root, path, raw)
    raw = before_shelf_reader_revision(root, path, raw)
    raw = before_generation_author_overview(root, path, raw)
    raw = before_stockout_sales_units(root, path, raw)
    raw = before_igpo_author_overview(root, path, raw)
    raw = before_apollo_author_overview(root, path, raw)
    raw = before_linkedin_author_overview(root, path, raw)
    raw = before_orpr_author_overview(root, path, raw)
    raw = before_deepstock_traffic_author_overview(root, path, raw)
    raw = before_uvr_author_overview(root, path, raw)
    raw = before_ogr_author_overview(root, path, raw)
    raw = before_trial_trace_author_overview(root, path, raw)
    raw = before_unirec_author_overview(root, path, raw)
    raw = before_ahe_author_overview(root, path, raw)
    raw = before_dcdn_author_overview(root, path, raw)
    raw = before_bitemporal_author_overview(root, path, raw)
    raw = before_forecast_critic_reader_09(root, path, raw)
    if path not in PATHS:
        return raw
    raw = before_reader_summary(root, path, raw)
    raw = before_overlap(root, path, raw)
    record = records(root)[path]
    revisions = [record]
    if 'later' in record:
        assert record['later']['before'] == record['after'], path
        revisions.append(record['later'])
    if 'score_followup' in record:
        followup = record['score_followup']
        assert followup['before'] == revisions[-1]['after'], path
        assert ids(raw) == followup['after'], path
        for change in reversed(followup['changes']):
            new = change['new'].encode()
            assert raw.count(new) == 1, path
            raw = raw.replace(new, change['old'].encode(), 1)
        assert ids(raw) == followup['before'], path
    for revision in reversed(revisions):
        assert ids(raw) == revision['after'], path
        new = revision['new'].encode()
        assert raw.count(new) == 1, path
        raw = raw.replace(new, revision['old'].encode(), 1)
        assert ids(raw) == revision['before'], path
    return raw


def paper_result_overview_hash(root, path, expected, algorithm):
    from proximal_cost_comparators import proximal_cost_comparators_hash
    from scope_planning_reader import scope_planning_reader_hash
    from ono_inventory_reader_03 import ono_inventory_reader_03_hash
    from stockout_reader_07 import stockout_reader_07_hash
    from vn2_diagram_08 import vn2_diagram_08_hash
    if path not in PATHS:
        expected = bitemporal_author_overview_hash(root, path, expected, algorithm)
        expected = dcdn_author_overview_hash(root, path, expected, algorithm)
        expected = ahe_author_overview_hash(root, path, expected, algorithm)
        expected = unirec_author_overview_hash(root, path, expected, algorithm)
        expected = trial_trace_author_overview_hash(root, path, expected, algorithm)
        expected = ogr_author_overview_hash(root, path, expected, algorithm)
        expected = uvr_author_overview_hash(root, path, expected, algorithm)
        expected = deepstock_traffic_author_overview_hash(root, path, expected, algorithm)
        reviewed = linkedin_author_overview_hash(root, path, expected, algorithm)
        reviewed = apollo_author_overview_hash(root, path, reviewed, algorithm)
        reviewed = generation_author_overview_hash(root, path, stockout_sales_units_hash(root, path, reviewed, algorithm), algorithm)
        reviewed = vn2_diagram_08_hash(root, path, stockout_reader_07_hash(root, path, ono_inventory_reader_03_hash(root, path, scope_planning_reader_hash(root, path, reviewed, algorithm), algorithm), algorithm), algorithm)
        return proximal_cost_comparators_hash(root, path, reviewed, algorithm)
    record = records(root)[path]
    assert expected == record['before'][algorithm], path
    latest = record.get('later', record)
    if 'score_followup' in record:
        followup = record['score_followup']
        assert followup['before'] == latest['after'], path
        latest = followup
    if 'reader_followup' in record:
        assert record['reader_followup']['before'] == latest['after'], path
        latest = record['reader_followup']
    reviewed = overlap_hash(root, path, latest['after'][algorithm], algorithm)
    reviewed = bitemporal_author_overview_hash(root, path, reviewed, algorithm)
    reviewed = orpr_author_overview_hash(root, path, reviewed, algorithm)
    reviewed = deepstock_traffic_author_overview_hash(root, path, reviewed, algorithm)
    reviewed = igpo_author_overview_hash(root, path, apollo_author_overview_hash(root, path, reviewed, algorithm), algorithm)
    reviewed = generation_author_overview_hash(
        root, path, stockout_sales_units_hash(root, path, reviewed, algorithm), algorithm
    )
    if path in SHELF_READER_PATHS:
        row = shelf_reader_receipt(root, path)
        assert reviewed == row['before'][algorithm], path
        return row['after'][algorithm]
    reviewed = vn2_diagram_08_hash(root, path, stockout_reader_07_hash(root, path, ono_inventory_reader_03_hash(root, path, scope_planning_reader_hash(root, path, reviewed, algorithm), algorithm), algorithm), algorithm)
    return proximal_cost_comparators_hash(root, path, reviewed, algorithm)
