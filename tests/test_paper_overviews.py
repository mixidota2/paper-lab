"""The reviewed paper summaries change only the overview in source and on the page."""
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
from quasid_reader_04 import before_quasid_reader_04

import pytest
import yaml

from catalog_summary_revision import before_catalog_summary

from paper_lab.build import build
from source_overview_corrections import before_hasterad_overview_correction
from prose_preservation import before_shelf_comparison_overview, before_shelf_placement_overview, before_accuracy_rank_reading
from prose_preservation import before_accuracy_metric_definition
from prose_preservation import before_harness_bench_reader_assets
from prose_preservation import before_agenttether_reader_assets
from prose_preservation import before_dcdn_reader_assets
from prose_preservation import before_episem_reader_assets
from prose_preservation import before_static_reader_assets
from prose_preservation import before_sidinspector_reader_assets
from prose_preservation import before_sidscope_reader_assets
from prose_preservation import before_series_reader_assets
from prose_preservation import before_retail_grain_reader_assets
from prose_preservation import before_icegr_reader_assets
from prose_preservation import before_coral_reader_assets
from prose_preservation import before_unipinrec_reader_assets
from prose_preservation import before_generation_reader_full_prose
from prose_preservation import before_sona_reader_assets
from prose_preservation import before_pinterest_reader_full_prose
from prose_preservation import before_unir2_reader_assets
from prose_preservation import before_sid_ope_reader_full_prose
from prose_preservation import before_quasid_reader_assets
from prose_preservation import before_sparse_inspection_full_prose
from prose_preservation import before_assortment_observation_reader_assets
from prose_preservation import before_zalando_reader_full_prose
from prose_preservation import before_bridging_reader_full_prose
from prose_preservation import before_perishables_reader_assets
from prose_preservation import before_trial_trace_all_full_prose, before_trace_all_full_prose, before_contextual_all_full_prose, before_featurearc_full_prose, before_execution_state_unlearning_full_prose, before_episem_full_prose, before_harness_r1_full_prose, before_swe_serve_full_prose, before_harness_zero_all_full_prose, before_sgc_all_full_prose, before_sparse_reader_all_full_prose, before_ono_reader_all_full_prose, before_flashvector_all_full_prose, before_t0_context_all_full_prose, before_forecast_critic_all_full_prose, before_reasoncast_all_full_prose, before_or_transformer_all_full_prose, before_assortment_all_full_prose, before_sim2real_all_full_prose, before_switch_hurdle_all_full_prose, before_retail_grain_all_full_prose, before_storewide_all_full_prose, before_wrapped_all_full_prose, before_wholefoods_all_full_prose, before_scaffold_gaia_full_prose, before_deletion_prefix_full_prose, before_forgetting_iclr_full_prose, before_harnesstokens_full_prose, before_bitemporal_full_prose, before_reusegr_full_prose, before_dream_full_prose, before_recevolve_full_prose, before_tmall_full_prose, before_snaplgr_full_prose, before_isd_full_prose, before_gryphonilsm_full_prose, before_gryphonv2_full_prose, before_gr4ad_full_prose, before_rest_full_prose, before_sam_full_prose, before_univa_full_prose, before_muser_full_prose, before_oneranker_full_prose, before_pushdualgen_full_prose, before_varg_full_prose, before_oxygenrec_full_prose, before_lige_full_prose, before_unirec_full_prose, before_youtube_rationales_full_prose, before_spotify_causal_full_prose, before_onetrans_full_prose, before_stockout_full_prose, before_agenttether_full_prose, before_hgenpush_full_prose, before_overview_figure_relocations, before_glide_full_prose, before_netflix_counterfactual_full_prose, before_dsi_full_prose, before_gatesid_full_prose, before_common_threshold_full_prose, before_grace_full_prose, before_uvr_full_prose, before_series_full_prose, before_hear_full_prose, before_angle_full_prose, before_otto_full_prose, before_apollopfn_full_prose, before_multi_harness_full_prose, before_autolr_full_prose, before_aura_full_prose, before_evopilot_full_prose, before_autorecsys_full_prose, before_pilot_full_prose, before_agentx_full_prose, before_retailbench_full_prose, before_traffic_value_full_prose, before_eval_grain_full_prose, before_exaone_full_prose, before_isomorph_full_prose, before_scope_full_prose, before_fbsde_full_prose, before_diff_projection_full_prose, before_radfl_full_prose, before_proximal_full_prose, before_igpo_full_prose, before_sabreagent_full_prose, before_invevolve_full_prose, before_deepstock_full_prose, before_orpr_full_prose, before_hasterad_full_prose, before_assortment_full_prose, before_vn2_full_prose, before_intervention_full_prose, before_ogr_full_prose, before_unique_full_prose, before_flashtrie_full_prose, before_pinterest_full_rewrite, before_ahe_full_prose, before_dcdn_full_prose, before_ono_full_rewrite, before_wrapped_produce_full_rewrite, before_static_constrained_full_rewrite, before_forecast_critic_full_rewrite, before_retail_grain_full_rewrite, before_switch_hurdle_full_rewrite, before_perishable_full_rewrite, before_sid_ope_full_rewrite, before_quasid_full_rewrite, before_semantic_id_pair_full_rewrite, before_forecast_pair_full_rewrite, before_harness_icegr_full_rewrite, before_tgr_full_rewrite, before_sona_full_rewrite, before_genpage_full_rewrite, before_unir2_full_rewrite, paper_overview_rewrite_hash, restored_before_paper_overview

ROOT = Path(__file__).resolve().parents[1]


def before_full_article_rewrites(root, path, current):
    from paper_result_overviews import before_paper_result_overview
    current = before_paper_result_overview(root, path, current)
    current = before_catalog_summary(root, path, current)
    current = before_accuracy_metric_definition(root, path, current)
    current = before_accuracy_rank_reading(root, path, current)
    current = before_shelf_placement_overview(root, path, current)
    current = before_coral_reader_assets(root, path, current)
    current = before_unipinrec_reader_assets(root, path, current)
    current = before_generation_reader_full_prose(root, path, current)
    current = before_assortment_observation_reader_assets(root, path, current)
    current = before_zalando_reader_full_prose(root, path, current)
    current = before_bridging_reader_full_prose(root, path, current)
    current = before_trial_trace_all_full_prose(root, path, current)
    current = before_trace_all_full_prose(root, path, current)
    if path.startswith('papers/contextual-deconvolution/'):
        current = before_contextual_all_full_prose(root, path, current)
    current = before_featurearc_full_prose(root, path, current)
    current = before_execution_state_unlearning_full_prose(root, path, current)
    current = before_episem_reader_assets(root, path, current)
    current = before_episem_full_prose(root, path, current)
    current = before_harness_r1_full_prose(root, path, current)
    current = before_swe_serve_full_prose(root, path, current)
    current = before_harness_zero_all_full_prose(root, path, current)
    current = before_sgc_all_full_prose(root, path, current)
    current = before_sparse_inspection_full_prose(root, path, current)
    current = before_sparse_reader_all_full_prose(root, path, current)
    current = before_ono_reader_all_full_prose(root, path, current)
    current = before_flashvector_all_full_prose(root, path, current)
    current = before_t0_context_all_full_prose(root, path, current)
    current = before_forecast_critic_all_full_prose(root, path, current)
    current = before_reasoncast_all_full_prose(root, path, current)
    current = before_or_transformer_all_full_prose(root, path, current)
    current = before_assortment_all_full_prose(root, path, current)
    current = before_sim2real_all_full_prose(root, path, current)
    current = before_switch_hurdle_all_full_prose(root, path, current)
    current = before_retail_grain_reader_assets(root, path, current)
    current = before_retail_grain_all_full_prose(root, path, current)
    current = before_storewide_all_full_prose(root, path, current)
    current = before_wrapped_all_full_prose(root, path, current)
    current = before_wholefoods_all_full_prose(root, path, current)
    current = before_scaffold_gaia_full_prose(root, path, current)
    current = before_deletion_prefix_full_prose(root, path, current)
    current = before_forgetting_iclr_full_prose(root, path, current)
    old = before_harnesstokens_full_prose(root, path, current)
    old = before_bitemporal_full_prose(root, path, old)
    old = before_reusegr_full_prose(root, path, old)
    old = before_dream_full_prose(root, path, old)
    old = before_recevolve_full_prose(root, path, old)
    old = before_tmall_full_prose(root, path, old)
    old = before_snaplgr_full_prose(root, path, old)
    old = before_isd_full_prose(root, path, old)
    old = before_gryphonilsm_full_prose(root, path, old)
    old = before_gryphonv2_full_prose(root, path, old)
    old = before_gr4ad_full_prose(root, path, old)
    old = before_rest_full_prose(root, path, old)
    old = before_sam_full_prose(root, path, old)
    old = before_univa_full_prose(root, path, old)
    old = before_muser_full_prose(root, path, old)
    old = before_oneranker_full_prose(root, path, old)
    old = before_pushdualgen_full_prose(root, path, old)
    old = before_varg_full_prose(root, path, old)
    old = before_oxygenrec_full_prose(root, path, old)
    old = before_lige_full_prose(root, path, old)
    old = before_unirec_full_prose(root, path, old)
    old = before_youtube_rationales_full_prose(root, path, old)
    old = before_spotify_causal_full_prose(root, path, old)
    old = before_onetrans_full_prose(root, path, old)
    old = before_stockout_full_prose(root, path, old)
    old = before_agenttether_reader_assets(root, path, old)
    old = before_agenttether_full_prose(root, path, old)
    old = before_hgenpush_full_prose(root, path, old)
    old = before_overview_figure_relocations(root, path, old)
    old = before_glide_full_prose(root, path, old)
    old = before_netflix_counterfactual_full_prose(root, path, old)
    old = before_dsi_full_prose(root, path, old)
    old = before_gatesid_full_prose(root, path, old)
    old = before_common_threshold_full_prose(root, path, old)
    from grace_reader_06 import before_grace_reader_06
    old = before_grace_reader_06(root, path, old)
    old = before_grace_full_prose(root, path, old)
    old = before_uvr_full_prose(root, path, old)
    old = before_series_reader_assets(root, path, old)
    old = before_series_full_prose(root, path, old)
    old = before_hear_full_prose(root, path, old)
    old = before_angle_full_prose(root, path, old)
    old = before_otto_full_prose(root, path, old)
    old = before_apollopfn_full_prose(root, path, old)
    old = before_multi_harness_full_prose(root, path, old)
    old = before_autolr_full_prose(root, path, old)
    old = before_aura_full_prose(root, path, old)
    old = before_evopilot_full_prose(root, path, old)
    old = before_autorecsys_full_prose(root, path, old)
    old = before_pilot_full_prose(root, path, old)
    old = before_agentx_full_prose(root, path, old)
    old = before_retailbench_full_prose(root, path, old)
    old = before_traffic_value_full_prose(root, path, old)
    old = before_eval_grain_full_prose(root, path, old)
    old = before_exaone_full_prose(root, path, old)
    old = before_isomorph_full_prose(root, path, old)
    old = before_scope_full_prose(root, path, old)
    old = before_fbsde_full_prose(root, path, old)
    old = before_diff_projection_full_prose(root, path, old)
    old = before_radfl_full_prose(root, path, old)
    old = before_proximal_full_prose(root, path, old)
    old = before_igpo_full_prose(root, path, old)
    old = before_sabreagent_full_prose(root, path, old)
    old = before_invevolve_full_prose(root, path, old)
    old = before_hasterad_overview_correction(root, path, old)
    old = before_deepstock_full_prose(root, path, old)
    from orpr_reader_download_revision import before_orpr_download
    old = before_orpr_download(root, path, old)
    old = before_orpr_full_prose(root, path, old)
    old = before_hasterad_full_prose(root, path, old)
    old = before_assortment_full_prose(root, path, old)
    old = before_vn2_full_prose(root, path, old)
    old = before_intervention_full_prose(root, path, old)
    old = before_ogr_full_prose(root, path, old)
    old = before_unique_full_prose(root, path, old)
    old = before_flashtrie_full_prose(root, path, old)
    old = before_ahe_full_prose(root, path, old)
    old = before_dcdn_reader_assets(root, path, old)
    old = before_dcdn_full_prose(root, path, old)
    old = before_ono_full_rewrite(root, path, old)
    old = before_wrapped_produce_full_rewrite(root, path, old)
    old = before_static_reader_assets(root, path, old)
    old = before_static_constrained_full_rewrite(root, path, old)
    old = before_forecast_critic_full_rewrite(root, path, old)
    old = before_retail_grain_full_rewrite(root, path, old)
    old = before_switch_hurdle_full_rewrite(root, path, old)
    old = before_perishables_reader_assets(root, path, old)
    old = before_perishable_full_rewrite(root, path, old)
    old = before_sid_ope_reader_full_prose(root, path, old)
    old = before_sid_ope_full_rewrite(root, path, old)
    old = before_quasid_reader_04(root, path, old)
    old = before_quasid_reader_assets(root, path, old)
    old = before_quasid_full_rewrite(root, path, old)
    old = before_sidinspector_reader_assets(root, path, old)
    old = before_sidscope_reader_assets(root, path, old)
    old = before_semantic_id_pair_full_rewrite(root, path, old)
    old = before_forecast_pair_full_rewrite(root, path, old)
    old = before_icegr_reader_assets(root, path, old)
    old = before_harness_bench_reader_assets(root, path, old)
    old = before_harness_icegr_full_rewrite(root, path, old)
    old = before_tgr_full_rewrite(root, path, old)
    old = before_sona_reader_assets(root, path, old)
    old = before_sona_full_rewrite(root, path, old)
    old = before_genpage_full_rewrite(root, path, old)
    old = before_unir2_reader_assets(root, path, old)
    old = before_unir2_full_rewrite(root, path, old)
    return before_pinterest_full_rewrite(root, path, before_pinterest_reader_full_prose(root, path, old))


class OverviewText(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.active = False
        self.parts = []
        self.feed(html)

    def handle_starttag(self, name, attrs):
        if name == 'section' and dict(attrs).get('id') == 'overview':
            self.active = True

    def handle_endtag(self, name):
        if name == 'section' and self.active:
            self.active = False

    def handle_data(self, text):
        if self.active:
            self.parts.append(text)


def test_scoped_source_transition_and_rendered_overviews(tmp_path):
    rows = json.loads((ROOT / 'tests/paper_overview_hashes.json').read_text())['files']
    assert len(rows) == 114
    site = tmp_path / 'site'
    build(root=ROOT, site_dir=site)
    anchors = {
        'accuracy-not-service-intermittent-demand': ('20,330件', '−0.555', '63%'),
        'ahe-beta-receipt': ('38課題', '21.9%', '33.3%', '3回', '137件', '34件'),
        'assortment-observation-budget': ('顧客1人', '同じ品揃え', 'より収益が低い商品を含まない品揃え', 'ゼロに近づく'),
        'contextual-deconvolution': ('約2割', 'XGBoost', '在庫シミュレーション'),
        'deep-cross-division': ('40.1%', '3.25%', '16.26%'),
        'discounted-perishables-forecast': ('676店舗', '1,077品目', '92.2%', '回帰', '値引き価格で出したか'),
        'episem-missing-evidence-recovery': ('6分野', '300組', '10モデル', '0.7〜45.3ポイント', '0.0〜58.4%'),
        'featurearc-inherited-defects-chain-gates': ('62.7%', '28.5%', '273回', '69回', '機能全体'),
        'glide-spotify-sid': ('21日間', '5.4%', '14.3%'),
        'grace-meta-ads-gtm-serving': ('23.55%', '40.42%', '条件を満たした候補', '人工データ', '53.6ミリ秒'),
        'hasterad-retail-substitution': ('54店舗', 'ブランド', '10.9%'),
        'inventory-common-threshold-history': ('約1.58倍', '2倍', '累積需要の条件付き確率'),
        'ono-inventory-forecast-selection': ('85,056', '85,093', '約0.04%'),
        'query-prefix-reuse': ('44,225件', '85.82%', '71.45 ms'),
        'retail-forecast-decision-grain': ('4つの公開データ源', '9単位すべて', 'Favoritaを除く8単位のうち3つ', '9.4%', '0.972', '欠品で売れなかった分'),
        'sabreagent-design-time-inventory': ('1,320事例', '0.6311', '0.5380'),
        'series-wise-validation': ('11のデータセット', '10種類', '約3割の系列', '全系列で', '0.857', '0.849'),
        'shelf-placement-options': ('6カテゴリ・237商品', '5店舗分の販売はシミュレーション', '粗利率には仮の値', '4.0%', '推定利益'),
        'storewide-shelf-decomposition': ('18条件', '16条件', '0.10〜0.29秒', '約69倍', '前半の計算は入っていません'),
        'switch-hurdle-intermittent-demand': ('WRMSSE', '0.6307', '0.6403'),
        'trace-verifier-brittleness': ('25件', '0.250', '15〜36%'),
        'trajectory-deletion-prefix-cost': ('42条件', '9,400回', '26評価', '19評価'),
        'trial-by-trace-evidence-boundaries': ('95課題', '3,420件', '31.1%'),
        'tsfm-sparse-event-ranking': ('5つ', '最大0.031', '30組中29組', '検証用データ', 'AmazonとM5'),
        'unipinrec': ('0.95%', '0.91%', '11.1%', '63.6%', 'PinRec', '後段の精密な順位付けは変えていません'),
        'walmart-demand-transfer': ('50カテゴリ', '代表5拠点', '予測誤差（WMAPE）が小さくなった'),
        'whole-foods-shelf': ('7.5%', '6.7%', '別々に試算', '改装案は部門の面積', '広さと費用', '粗利が増えた割合でもありません'),
        'wrapped-produce-placement-controlled-trial': ('36店舗', '0.32標準偏差', '3.3ポイント'),
        'bridging-forecast-accuracy-inventory-kpis': ('48条件', '0.43', '0.52', '供給量に上限を置いていません'),
        'case-against-generation-retrieval': ('Recall@10', '4.3〜35.3%', '同じモデル規模', '0.5%', '予測損失'),
        'orpr-or-guided-pretrain-reinforce-inventory': ('331商品', '5.27日', '29.95%', '無作為には振り分けず'),
        'spotify-incremental-recommendation-causal': ('2日以内', '7.1%', '0.37%', '0.86%減から0.21%増'),
        'constrained-deep-inventory-fbsde': ('50商品', '0.001%未満', '81.5%'),
        'deepstock-policy-regularized-inventory-drl': ('2025年4月', '海外商品で約1日', '国内商品で約2日', '従来方式の数値は試算'),
        'exaone-demand-routed-tsfm': ('22のデータセット', '1.0667', '1.0742', '1.0818'),
        'reasoncast-agentic-demand-forecasting': ('33.10%', '32.63%', '7.91%', '9.59%'),
        'apollopfn': ('モデルの重みは更新しません', '約5.7%', 'TabPFN-TS'),
        'evaluation-choices-forecasting-leaderboard': ('19手法中2位', '25手法中23位', '買い手別で17位'),
        'forecast-critic': ('0.88', '0.97', '少なくとも10%'),
        'quasid-collision-qualified-sid': ('TIGER', '0.0211', '0.0230', 'NDCG@5', 'GMV-S2', '0.55%', '2.38%'),
        'scope-coupled-supply-chain-policies': ('18のシナリオ', '1.58%', '実現利益'),
        'sidinspector-mapping-diagnostics': ('23,742商品', '97.7%', 'ReSID/GAOQ', '0.154', '0.447', '公式GRIDの学習手順全体'),
        'flashtrie-gpu-beam': ('8億件', '46.3 ms', '1.9 ms', '3.3 ms', '0.71%'),
        'invevolve-whitebox-inventory-evolution': ('25件', '13件', '30件中20件', 'シミュレーション'),
        'netflix-counterfactual-observability': ('11件', '0.8212', '別の枠や個々の作品', '候補に入る確率', '正例ラベル'),
        'rest-sequence-ranking': ('履歴を処理する部分だけ', '1.31%', '11.93%', '50ミリ秒', '売上の増加率ではありません'),
        'angle-tencent-one-step-retrieval': ('2.16%', '5.01%', '精密ランキング'),
        'gr4ad-ads-generative': ('4.28%', '117%', 'DLRM', 'OneRec-V2', '4億人'),
        'gryphon-v2-cascade': ('7分以上', '1.41%', '1.62%', '応答時間は同程度', '3.81%', '56.54%', '重ならない二つの群'),
        'proximal-residual-value-inventory-placement': ('5.0%', '0.950', '配送・移送費用'),
        'intervention-paradox': ('0.936', '64%から38%', '5.8%から8.6%', '14.7%から13.4%'),
        'igpo-huawei-inventory-grounded-search': ('14日間', '3.17%', '1,000件', '38.9%',
                                               '調べた範囲では確認できない', '各群500件ずつ'),
        'isomorph-supply-chain-digital-twin': ('13拠点', '16本', '0.828', '0.721'),
        'agent-reasoning-forgetting-externalized-state': ('67.31%', '36.15%', '0.7376', '0.7178'),
        'autolr-dashen': ('1,586件', '公開判断', '9件', '何割が本番で改善したかは分かりません'),
        'beyond-scalar-dsi-watchtime': ('こうした確率や予測のばらつき', '1.9〜8.5%', '公開データ3種類'),
        'onetrans-v2-cascade-unification': ('3段階', '利用者を無作為', '9.74%', '共有だけ'),
        'retailbench-long-horizon-store-agents': ('7つのモデル', '180日', '24,350.98', '131,510.42', '平均や実店舗の成績ではありません'),
        'traffic-forecast-to-decision-value': ('29日分', '4.03%', '3.92%', '9カ所のうち2カ所', '6.09%', '3.39%', '3.78%', '95%信頼区間も差がゼロの場合を含みます'),
        'vn2-stockout-catboost': ('計3つ学習', '6回発注', '総合1位', '第3〜8週の599組', '4,334ユーロ', '3,763ユーロ', '13.2%'),
        'zalando-sales-event-pricing-forecast-optimize': ('12市場', '23件', '無作為に割り付け', '6.00%', '0.79〜11.03%', '従来の運用と同等だったとは言えません', '計算にかかる時間は数時間から数分', '2.23%', '0.56%', '需要予測モデルだけを変えたときの効果ではありません'),
        'sim2real-policy-conditioned-inbound-forecast': ('同じ構造', '新ルール導入後の入荷実績', '15.2%から13.2%', '28.1%から9.4%'),
        'linkedin-prediction-to-incrementality': ('8週間', '無作為', '7.20%', '0.31〜14.09%', '配信方式全体', '0.46ドル', '0.39ドル'),
        'pinterest-causal-retrieval-shopping': ('しきい値', '約40%', '0.26%', '1.10%', '85%減らしたのは別の群'),
        'otto-gbdt-vs-dnn-ltr': ('8週間', '1.86%', '0.56%', '1.48%', 'A/Bテストには含まれていません'),
        'uvr-wolt-trial-reorder': ('10カ国', '2週間', '5.5%', '0.16%', '6カ国中5カ国'),
        'genpage-netflix-homepage': ('14日間', '約2億', '従来比で0.24%', '0.17〜0.30%', 'ホーム画面の推薦を返すまでの処理時間も20%', '従来の候補生成も置き換える構成'),
        'tgr': ('CCFormer', '3.57%', 'BARGE', '0.60%', 'HiGR', '1.22%', 'TGR-Reason', '13.09%'),
        'sona-yandex-music': ('各群に15%', '7日間', '4.53%', '6.30%', 'Active Users', '教師を動かしません', '全利用者にはまだ展開していません'),
        'unir2-sequence-unify': ('5%', '2週間', '1.177%', '2.569%', 'OneLive', '推薦の全段階を置き換えた結果でもありません'),
        'gatesid-coldstart-ranking': ('二つの表現', '0.6297', '0.6306', '0.6516', '0.6541', '2週間', '2.6%', '5.6%', '5ミリ秒未満'),
        'icegr-baidu-intent-generative-retrieval': ('5億パラメータ', '最終結果に直接', '3.52%', '15.96%', '7.53%', '20%を対象', '商品表示1回あたり', '支払いの有無'),
        'ogr-once-generated-ranked': ('3%', '1週間', '1.120%', '本番の応答時間が約2.2倍速くなったという測定結果ではありません'),
        'sid-ope-hierarchy': ('KuaiRand', 'SNIPS', '0.155', '0.087', '同じ数のグループ'),
        'muser-baidu-long-sequence-multi-interest': ('最大10万件', '6通り', '0.26%', '0.89%', '23.51%', '22.32%'),
        'unique-baidu-unified-retrieval-ranking': ('1週間', '0.96%', '1.08%', '99パーセンタイルで89ミリ秒', '推薦画面全体の応答時間ではありません'),
        'unirec-chain-of-attribute': ('ランディングページ', '20%', '5.37%', '4.76%', '5.60%'),
        'snaplgr-snapchat': ('7日間', '0.37%', '4.624%', '11.11%', '視聴時間が2.40倍になったわけではありません'),
        'assortment-replenishment-hard-constraints': ('飲料データ', '13.8%', '12.4%', '棚在庫に下限を設けなかった場合', '店舗の利益や補充作業の変化は測っていません'),
        'ra-dfl-risk-aware-decision-focused-inventory': ('4.903', '4.721', '5.380', '過去の販売数を需要の代わり', '実店舗で在庫の配り方を変えて費用を測ったわけではありません'),
        't0-tsfm-forecasting-with-context': ('36.7', '43.0', '6.3ポイント', '19課題', '11課題', '43%減りました'),
        'youtube-music-llm-rationales-discovery': ('22.43%', '16.93〜27.93%', '8.07%', '理由文だけ', 'YouTube Music全体の利用継続率や再生数の増加率ではありません'),
        'cq-sid-eg-grpo-tmall': ('2週間','1.15%','0.40%','72.63%','既存の順位付け'),
        'sidscope-diagnostics': ('0.976','0.900','0.083','−0.564から0.205','本番でのA/Bテストはありません','NDCG@20','6.4%','3.4%','探索記録が分母'),
        'understanding-sids-isd': ('32.2%','0.0295','0.0387','31.2%','IDを作り直す方法ではありません'),
        'varg-tmall-value-generative-retrieval': ('予備順位付けを通さず','20%','14日間','1.45%','0.22%','6.39%から6.44%','30.88%から36.35%'),
        'hgenpush-kuaishou-heterogeneous-push-gr': ('投稿者の動画を探します','予備の順位付けを経ず','39.15%','0.181%','5%水準で有意な差がありませんでした'),
        'lige-gr-meta-listwise': ('7日間','1.14%','0.72%','0.52%減','別々の比較です'),
        'oxygenrec-v2-idgr': ('後の行動をモデルに渡しません','6つの配信面','1.61〜4.44%','4.25%','追加学習の結果を他の画面にも当てはめることはできません'),
        'pushdualgen-kuaishou': ('14日間','15%を二群に等分','64.46%から69.94%','0.053%から0.033%','42.2%','36.6%','説明文を通知に表示することだけの効果も、この比較からは分かりません'),
        'agenttether-repair': ('最初に失敗した83件','39件','49件','失敗した課題も3件','全課題に対する成功率ではありません'),
        'scaffold-effects-gaia': ('5つのモデル','3回の試行','最大28ポイント','全モデルの平均ではない'),
        'harness-bench': ('初版の表2','106課題と8モデル','76.2点','52.4点','23.8ポイント'),
        'harness-buys-tokens-not-pass-rate': ('難しいコード修正45課題','約13%','約26%','約8〜9ポイント','約14ポイント','3〜4倍'),
        'gryphon-ilsm': ('0.8209から0.8552','7日間','3,000件から1,000件','0.25%増','従来と同等だったとも'),
        'sam-d2q-aliexpress-doc2query': ('4%','21日間','2.27%','0.53%','3.38%増','この時系列を確定できません'),
        'static-constrained-gr': ('0.033ミリ秒','0.25%','5.1%','実験期間ではありません','視聴回数','候補をすべて7日以内に絞ったわけではありません'),
        'univa-commercial-sid-gar': ('1.50%','初版に5%','第2版に20%','どちらか片方の効果は分かりません'),
        'agentx-kuaishou': ('3週間','374案','10件','8倍','約3.7倍','無作為に割り付けた比較ではありません'),
        'aura-disney-agentic-rec-diagnosis': ('それぞれ約10万件','25項目','15から23','17から24','1,911件','±0.1%','推薦の改善を本番では確認していません'),
        'auto-recsys-harness': ('31回','4.0回から1.3回','平均0.5回','対照群のない運用記録'),
        'coral-meta-config-harness': ('0.15%','0.16%','訪問の回数','人が運用を監督','費用を減らせた額','44%','総費用が44%下がったという意味ではありません'),
        'harness-r1': ('44.3%から53.6%','9.3ポイント','同じ重み','全体の改善になるわけではありません'),
        'harness-zero-distillation': ('23.3%から44.3%','41.7%','30.0%','38.0%','全課題を合算した成功率ではありません'),
        'multi-harness-rl': ('1課題を8回ずつ','0.25ポイント','−0.48から+1.02','2.14%から9.27%'),
        'sgc-state-grounded-conditioning': ('200セッション','1,000回答','96.7%','83.5%','26.5%','勝率'),
        'execution-state-unlearning': ('80%','32%','モデルの重みは変えません','選択への影響','候補を避けた割合'),
        'flashvector-unity-serving-stack-agent': ('2.00倍','30倍','1.10倍','広告のクリック率'),
        'hear-harness-engine-serving-protocol': ('481秒から299秒','63.1秒から28.3秒','74.2秒から51.1秒','負荷によって'),
        'swe-serve-inference-serving-agents': ('53課題','19課題','627件','45.9%','69.4%','同じ変更のまま'),
        'dream-taobao-agentic-control': ('2.06%','2.71%','同じ従来方式','足し合わせられません'),
        'evopilot-verify-dont-trust-autoresearch': ('22ポイント','評価に使った件数がそろっていない','担当者が調べると','3.20ポイント','0.66%'),
        'pilot-experiment-lifecycle': ('五つの実験グループ','1.00%','1.40%','ROAMの53.3%からPILOTの93.3%','別々の時期'),
        'recevolve-autonomous-rec': ('41件','0.4796から0.5751','3.77%','変更を取り消し','算出方法や試験期間を示していません'),
    }
    from deepstock_traffic_author_overviews import PATHS as followup_revisions
    from paper_result_overviews import PATHS as paper_result_revisions
    from hgenpush_author_overview import PATHS as hgenpush_revisions
    from sam_author_review import PATHS as sam_author_review_paths
    exact_later_revisions = paper_result_revisions | followup_revisions | hgenpush_revisions | sam_author_review_paths

    revised = json.loads((ROOT / 'tests/shelf_comparison_overview_receipt.json').read_text())
    assert set(revised) == {'papers/whole-foods-shelf/lab.yaml', 'papers/storewide-shelf-decomposition/lab.yaml'}
    for path in revised:
        from paper_result_overviews import before_paper_result_overview
        after = before_paper_result_overview(ROOT, path, (ROOT / path).read_bytes())
        before = before_shelf_comparison_overview(ROOT, path, after)
        old_doc, new_doc = map(yaml.safe_load, (before, after))
        assert old_doc['sections'].pop('overview') != new_doc['sections'].pop('overview')
        assert old_doc == new_doc
        assert before.replace(revised[path]['old'].encode(), revised[path]['new'].encode(), 1) == after
        with pytest.raises(AssertionError):
            before_shelf_comparison_overview(ROOT, path, after+b'\n')
    for path, row in rows.items():
        raw = before_full_article_rewrites(ROOT, path, (ROOT / path).read_bytes())
        previous = restored_before_paper_overview(ROOT, path, raw)
        old, new = map(yaml.safe_load, (previous, raw))
        overview = new['sections'].pop('overview')
        assert overview != old['sections'].pop('overview')
        assert new == old
        for alg in ('sha256', 'blob'):
            assert paper_overview_rewrite_hash(ROOT, path, row['before_' + alg], alg) == row['after_' + alg]
            with pytest.raises(AssertionError):
                paper_overview_rewrite_hash(ROOT, path, row['after_' + alg], alg)
        slug = Path(path).parent.name
        html = (site / 'papers' / f'{slug}.html').read_text()
        parsed = OverviewText(html)
        text = ''.join(parsed.parts)
        assert '概要' in text
        live_overview = (yaml.safe_load((ROOT / path).read_bytes())['sections']['overview']
                         if path in exact_later_revisions or slug in {'linkedin-prediction-to-incrementality', 'intervention-paradox', 'otto-gbdt-vs-dnn-ltr', 'ra-dfl-risk-aware-decision-focused-inventory', 'evopilot-verify-dont-trust-autoresearch', 'orpr-or-guided-pretrain-reinforce-inventory', 'angle-tencent-one-step-retrieval', 'glide-spotify-sid', 'exaone-demand-routed-tsfm', 'youtube-music-llm-rationales-discovery',
                                         'isomorph-supply-chain-digital-twin',
                                         'onetrans-v2-cascade-unification',
                                         'bridging-forecast-accuracy-inventory-kpis',
                                     'unique-baidu-unified-retrieval-ranking', 'vn2-stockout-catboost', 'snaplgr-snapchat',
                                     'muser-baidu-long-sequence-multi-interest',
                                     'hasterad-retail-substitution', 'igpo-huawei-inventory-grounded-search', 'gryphon-v2-cascade',
                                     'spotify-incremental-recommendation-causal', 'varg-tmall-value-generative-retrieval',
                                     'autolr-dashen', 'rest-sequence-ranking',
                                     'evaluation-choices-forecasting-leaderboard',
                                     'beyond-scalar-dsi-watchtime',
                                     'apollopfn',
                                     'scope-coupled-supply-chain-policies',
                                     'proximal-residual-value-inventory-placement',
                                     'sabreagent-design-time-inventory',
                                     'constrained-deep-inventory-fbsde',
                                     'walmart-demand-transfer',
                                     'grace-meta-ads-gtm-serving', 'unirec-chain-of-attribute',
                                     'cq-sid-eg-grpo-tmall',
                                     'recevolve-autonomous-rec',
                                     'dream-taobao-agentic-control', 'deepstock-policy-regularized-inventory-drl',
                                     'query-prefix-reuse',
                                     'harness-buys-tokens-not-pass-rate',
                                     'agent-reasoning-forgetting-externalized-state',
                                     'trajectory-deletion-prefix-cost',
                                     'scaffold-effects-gaia', 'whole-foods-shelf', 'shelf-placement-options',
                                     'wrapped-produce-placement-controlled-trial',
                                     'storewide-shelf-decomposition',
                                     'retail-forecast-decision-grain',
                                     'switch-hurdle-intermittent-demand',
                                     'sim2real-policy-conditioned-inbound-forecast',
                                     'assortment-replenishment-hard-constraints',
                                     'reasoncast-agentic-demand-forecasting',
                                     'forecast-critic',
                                     't0-tsfm-forecasting-with-context',
                                     'flashvector-unity-serving-stack-agent',
                                     'ono-inventory-forecast-selection',
                                     'tsfm-sparse-event-ranking',
                                     'sgc-state-grounded-conditioning',
                                     'harness-zero-distillation',
                                     'swe-serve-inference-serving-agents',
                                     'harness-r1',
                                     'episem-missing-evidence-recovery',
                                     'execution-state-unlearning',
                                     'featurearc-inherited-defects-chain-gates',
                                     'contextual-deconvolution',
                                     'harness-bench',
                                     'agenttether-repair',
                                     'static-constrained-gr',
                                     'deep-cross-division',
                                     'ahe-beta-receipt',
                                     'netflix-counterfactual-observability',
                                     'accuracy-not-service-intermittent-demand',
                                     'sidinspector-mapping-diagnostics',
                                     'sidscope-diagnostics',
                                     'series-wise-validation',
                                     'icegr-baidu-intent-generative-retrieval',
                                     'coral-meta-config-harness',
                                     'unipinrec',
                                     'case-against-generation-retrieval',
                                     'sona-yandex-music',
                                     'pinterest-causal-retrieval-shopping',
                                     'unir2-sequence-unify',
                                     'sid-ope-hierarchy',
                                     'quasid-collision-qualified-sid',
                                     'assortment-observation-budget',
                                     'zalando-sales-event-pricing-forecast-optimize',
                                     'discounted-perishables-forecast',
                                     'trace-verifier-brittleness',
                                     'trial-by-trace-evidence-boundaries',
                                     'ogr-once-generated-ranked',
                                     'invevolve-whitebox-inventory-evolution',
                                     'inventory-common-threshold-history',
                                     'pilot-experiment-lifecycle', 'oxygenrec-v2-idgr', 'gr4ad-ads-generative', 'uvr-wolt-trial-reorder', 'agentx-kuaishou', 'lige-gr-meta-listwise', 'flashtrie-gpu-beam', 'univa-commercial-sid-gar', 'pushdualgen-kuaishou', 'gatesid-coldstart-ranking'} else overview)
        assert live_overview.split('\n')[0] in text
        if slug == 'evaluation-choices-forecasting-leaderboard':
            from paper_result_overviews import before_reader_summary
            historic = yaml.safe_load(before_reader_summary(ROOT, path, (ROOT / path).read_bytes()))['sections']['overview']
            assert all(value in historic for value in anchors[slug])
            assert all(value in text for value in ('625組', '16位', '0.02', '54.6%'))
        elif slug == 'whole-foods-shelf':
            from prose_preservation import before_wholefoods_paper_simulation_scope
            old = yaml.safe_load(before_wholefoods_paper_simulation_scope(
                ROOT, path, (ROOT / path).read_bytes()
            ))['sections']['overview']
            assert all(value in old for value in anchors[slug])
            assert all(value in text for value in (
                '面積の上限', 'どこに置くかではなく', '改装案で7.5%', '新店案で6.7%',
                'この差は利益の差ではありません', '基準手法や対象店舗数',
            ))
        else:
            assert all(value in text for value in anchors[slug])
        with pytest.raises(AssertionError):
            restored_before_paper_overview(ROOT, path, raw + b'\n')


def test_download_mirror_replaces_only_the_overview():
    receipt = json.loads((ROOT / 'tests/paper_overview_hashes.json').read_text())
    assert set(receipt['mirrored']) == {f'papers/{slug}/README.md' for slug in (
        'bridging-forecast-accuracy-inventory-kpis',
        'constrained-deep-inventory-fbsde',
        'deepstock-policy-regularized-inventory-drl',
        'reasoncast-agentic-demand-forecasting',
        'scope-coupled-supply-chain-policies',
        'flashtrie-gpu-beam',
        'invevolve-whitebox-inventory-evolution',
        'beyond-scalar-dsi-watchtime',
        'onetrans-v2-cascade-unification',
        'angle-tencent-one-step-retrieval',
        'gr4ad-ads-generative',
        'proximal-residual-value-inventory-placement',
        'intervention-paradox',
        'igpo-huawei-inventory-grounded-search',
        'isomorph-supply-chain-digital-twin',
        'agent-reasoning-forgetting-externalized-state',
        'retailbench-long-horizon-store-agents',
        'traffic-forecast-to-decision-value',
        'zalando-sales-event-pricing-forecast-optimize',
        'sim2real-policy-conditioned-inbound-forecast',
        'linkedin-prediction-to-incrementality',
        'pinterest-causal-retrieval-shopping',
        'uvr-wolt-trial-reorder',
        'genpage-netflix-homepage',
        'sona-yandex-music',
        'unir2-sequence-unify',
        'gatesid-coldstart-ranking',
        'icegr-baidu-intent-generative-retrieval',
        'ogr-once-generated-ranked',
        'muser-baidu-long-sequence-multi-interest',
        'unique-baidu-unified-retrieval-ranking',
        'unirec-chain-of-attribute',
        'snaplgr-snapchat',
        'ra-dfl-risk-aware-decision-focused-inventory',
        't0-tsfm-forecasting-with-context',
        'youtube-music-llm-rationales-discovery',
        'cq-sid-eg-grpo-tmall',
        'sidscope-diagnostics',
        'varg-tmall-value-generative-retrieval',
        'hgenpush-kuaishou-heterogeneous-push-gr',
        'lige-gr-meta-listwise',
        'oxygenrec-v2-idgr',
        'pushdualgen-kuaishou',
        'harness-buys-tokens-not-pass-rate',
        'sam-d2q-aliexpress-doc2query',
        'static-constrained-gr',
        'univa-commercial-sid-gar',
        'agentx-kuaishou',
        'auto-recsys-harness',
        'coral-meta-config-harness',
        'harness-zero-distillation',
        'sgc-state-grounded-conditioning',
        'flashvector-unity-serving-stack-agent',
        'hear-harness-engine-serving-protocol',
        'swe-serve-inference-serving-agents',
        'dream-taobao-agentic-control',
        'evopilot-verify-dont-trust-autoresearch',
        'pilot-experiment-lifecycle',
        'recevolve-autonomous-rec',
    )}
    for path, row in receipt['mirrored'].items():
        source = before_full_article_rewrites(ROOT, row['source'], (ROOT / row['source']).read_bytes())
        previous = restored_before_paper_overview(ROOT, row['source'], source)
        old, new = (yaml.safe_load(raw)['sections']['overview'].encode() for raw in (previous, source))
        if row.get('mirror_excludes_unchanged_figure'):
            assert Path(path).parent.name in {'genpage-netflix-homepage', 'gatesid-coldstart-ranking', 'agentx-kuaishou'}
            old, old_figure = old.split(b'\n\n<figure', 1)
            new, new_figure = new.split(b'\n\n<figure', 1)
            assert new_figure == old_figure
        if 'prior_mirror' in row:
            slug = Path(path).parent.name
            prior_paragraphs = {
                'proximal-residual-value-inventory-placement': 2,
                'retailbench-long-horizon-store-agents': 1,
                'pinterest-causal-retrieval-shopping': 1,
                'gatesid-coldstart-ranking': 2,
                'icegr-baidu-intent-generative-retrieval': 1,
                'muser-baidu-long-sequence-multi-interest': 1,
                'unique-baidu-unified-retrieval-ranking': 1,
                'unirec-chain-of-attribute': 1,
                'ra-dfl-risk-aware-decision-focused-inventory': 2,
                't0-tsfm-forecasting-with-context': 1,
                'youtube-music-llm-rationales-discovery': 2,
                'cq-sid-eg-grpo-tmall': 2,
                'varg-tmall-value-generative-retrieval': 1,
                'hgenpush-kuaishou-heterogeneous-push-gr': 1,
                'lige-gr-meta-listwise': 1,
                'univa-commercial-sid-gar': 1,
                'auto-recsys-harness': 2,
                'coral-meta-config-harness': 2,
                'flashvector-unity-serving-stack-agent': 1,
                'evopilot-verify-dont-trust-autoresearch': 1,
            }
            assert slug in prior_paragraphs
            old = row['prior_mirror'].encode()
            assert len(old.decode().split('\n\n')) == prior_paragraphs[slug]
        download = before_full_article_rewrites(ROOT, path, (ROOT / path).read_bytes())
        count = row.get('mirror_count',1)
        assert count == (2 if Path(path).parent.name in {'sam-d2q-aliexpress-doc2query', 'harness-zero-distillation', 'swe-serve-inference-serving-agents'} else 1)
        assert download.count(new) == count
        assert download.count(old) == int(Path(path).parent.name in {
            'reasoncast-agentic-demand-forecasting', 'scope-coupled-supply-chain-policies', 'onetrans-v2-cascade-unification',
        })
        restored = download.replace(new, old)
        for alg, before, after in (
            ('sha256', hashlib.sha256(restored).hexdigest(), hashlib.sha256(download).hexdigest()),
            ('blob', *(hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest() for raw in (restored, download))),
        ):
            assert (before, after) == (row['before_' + alg], row['after_' + alg])
            assert paper_overview_rewrite_hash(ROOT, path, before, alg) == after
            with pytest.raises(AssertionError):
                paper_overview_rewrite_hash(ROOT, path, after, alg)
