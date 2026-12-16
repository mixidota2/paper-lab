"""Keep mathematical wording and mirrored reader explanations consistent."""
from pathlib import Path
import re
import yaml
import pytest

ROOT = Path(__file__).resolve().parents[1]


def normalized(text):
    return re.sub(r'\s+', '', text)


def test_inventory_threshold_includes_equality_and_explains_clock():
    source = ROOT / 'papers/inventory-common-threshold-history'
    lab = yaml.safe_load((source / 'lab.yaml').read_text())
    method = (source / 'method.md').read_text()
    ui = (source / 'interactive.html').read_text()
    assert '閾値に達した商品単位を発注' in lab['summary']
    assert 'zₜ(u)≥ρ' in method
    assert '閾値を超え' not in lab['summary'] + method
    assert '共通閾値ρに達した単位を発注' in ui
    assert '経過時間ではありません' in ui
    assert '需要経路「0 → 0 → 2」' in ui


@pytest.mark.parametrize('slug', [
    'hear-harness-engine-serving-protocol',
    'sim2real-policy-conditioned-inbound-forecast',
    'harness-buys-tokens-not-pass-rate',
    'traffic-forecast-to-decision-value',
    'bridging-forecast-accuracy-inventory-kpis',
])
def test_download_matches_all_mirrored_sections(slug):
    source = ROOT / 'papers' / slug
    lab = yaml.safe_load((source / 'lab.yaml').read_text())
    readme = normalized((source / 'README.md').read_text())
    for value in [*lab['core_idea'].values(), *lab['sections'].values()]:
        if value.endswith('.md'):
            value = (source / value).read_text()
            if value.startswith('# 原論文と最小実験の対応\n'):
                value = value.split('\n', 1)[1]
        assert normalized(value) in readme


def test_assortment_definitions_precede_symbol_only_output():
    source = ROOT / 'papers/assortment-observation-budget'
    ui = (source / 'interactive.html').read_text()
    method = (source / 'method.md').read_text()
    assert ui.index('cut kは収益順') < ui.index('__ASUMMARY__')
    assert ui.index('値引きの設定ではありません') < ui.index('__ASUMMARY__')
    assert method.index('集合を[k]と書き') < method.index('B/Cの収益')
    assert '方策ごとに未知の選好全体にわたる最悪時後悔' in (source / 'evidence.md').read_text()


def test_batch08_definitions_and_comparison_denominators():
    from paper_lab.batch08 import SIM, HARNESS, TRAFFIC
    from paper_lab.display_labels import LABELS
    assert SIM.index('Gは容量目標') < SIM.index('class="flow"')
    sim = yaml.safe_load((ROOT/'papers/sim2real-policy-conditioned-inbound-forecast/lab.yaml').read_text())
    assert '週ごとの絶対誤差をその週の実績で割って平均した誤差率（MAPE）' in sim['sections']['overview']
    assert HARNESS.index('仮定した成功率差Δ') < HARNESS.index('data-power')
    assert TRAFFIC.index('同じ候補で基準予測を使ったときの費用で割ります') < TRAFFIC.index('data-toy')
    assert '一定値の基準予測' in LABELS['traffic-forecast-to-decision-value']['value_percent']
    method=(ROOT/'papers/harness-buys-tokens-not-pass-rate/method.md').read_text()
    assert '差がないとする検定では確率を1/2' in method and '仮定した差のもとで' in method
    guide=(ROOT/'guides/forecast-to-replenishment.md').read_text()
    assert guide.index('GMVは流通取引総額') < guide.index('<!-- EVIDENCE_CARDS -->')
    assert '未実施の計画' in guide and '実データで比較を始めるための計画' in guide


def test_whole_foods_explains_response_and_distinguishes_toy_from_evidence():
    source = ROOT / 'papers/whole-foods-shelf'
    lab = yaml.safe_load((source / 'lab.yaml').read_text())
    assert '面積が1%変わると、各部門の週販売数量が何%変わるか' in lab['core_idea']['author_claim']
    assert '罰則が係数を小さくする問題に対処' in lab['core_idea']['research_bot_interpretation']
    explanation = lab['sections']['executable_understanding']
    assert 'A部門の面積を10から90まで1ずつ増やすと、B部門の面積は1ずつ減る' in explanation
    assert all(term in explanation for term in ('折れ線はA部門の面積ごとの点数', '棒グラフは、面積を50ずつ配る案と、81案のうち点数が最も高い案を比べます'))
    assert '売上金額には換算していません' in explanation
    assert '最大値は等分案を下回りません' in lab['sections']['results']
    assert '信頼区間（CI）' in (source / 'mapping.md').read_text()


def test_forecast_prose_defines_denominators_and_information_boundaries():
    def lab(slug):
        return yaml.safe_load((ROOT/'papers'/slug/'lab.yaml').read_text())
    vn = lab('vn2-stockout-catboost')
    assert '8週すべての販売数の平均と、在庫を使い切った週を除いた販売数の平均を比べます。' in vn['sections']['executable_understanding']
    assert '残った週の平均は8週全体の需要の平均を表しません' in vn['sections']['what_we_verified']
    assert '1週も残らなければ、平均は出せません' in vn['interactives'][0]['caption']
    cd = lab('contextual-deconvolution')
    assert '費用比は保管単価を欠品単価で割った値' in cd['sections']['executable_understanding']
    assert '次の期への持ち越しはない' in cd['interactives'][0]['caption']
    fc = lab('forecast-critic')
    assert not fc['interactives']
    assert '再現率は不適切な予測の総数のうち検出できた割合' in fc['sections']['executable_understanding']
    assert '監視を導入すれば誤差が10%改善するという結果ではない' in fc['sections']['evidence']
    ap = lab('apollopfn')
    assert not ap['interactives']
    assert '予測誤差の絶対値を全期間で平均' in ap['sections']['executable_understanding']
    assert '販促効果の大きさは既知と仮定' in ap['sections']['executable_understanding']
    cd_verified = cd['sections']['what_we_verified']
    for phrase in ('需要と在庫の数量を8期分固定','総費用が安い在庫の置き方が入れ替わります','在庫は期をまたいで持ち越しません','論文の発注シミュレーションを再現したものではありません'):
        assert phrase in cd_verified
    assert fc['sections']['executable_understanding'].split('\n')[0] in fc['sections']['what_we_verified']
    ap_verified = ap['sections']['what_we_verified']
    assert all(k in ap_verified for k in ('9条件', '2.25', '原論文のモデルは検証していません'))
    assert ap['sections']['executable_understanding'].split('\n')[0] not in ap_verified
    method = (ROOT/'papers/vn2-stockout-catboost/method.md').read_text()
    assert '誤差を二乗して平均し、平方根を取った値（RMSE）' in method
    assert '予測値を元の個数へ戻し、誤差の絶対値の平均（MAE）' in method


def test_order_completion_and_quantity_fill_are_distinct():
    a = ROOT/'papers/accuracy-not-service-intermittent-demand'
    b = ROOT/'papers/bridging-forecast-accuracy-inventory-kpis'
    from accuracy_reader_19 import before_accuracy_reader_19

    def old(filename):
        f = a / filename
        return before_accuracy_reader_19(ROOT, f.relative_to(ROOT).as_posix(), f.read_bytes()).decode()

    first = yaml.safe_load(old('lab.yaml'))
    second = yaml.safe_load((b/'lab.yaml').read_text())
    assert '注文完納率（COFR）は、全明細を満たした注文数を全注文数で割った値' in first['sections']['problem']
    assert '需要196個のうち147個（75%）をすぐに満たしました' in second['sections']['results']
    assert '品目ごとの比を平均した値ではない' in old('method.md')
    assert '評価期間中の需要で更新しない' in (b/'method.md').read_text()
    assert '未納分を翌日へ繰り越さない' in (b/'method.md').read_text()
    # This older download mirrors only its summary and verification scope.
    readme = normalized(old('README.md'))
    for value in [first['summary'], first['sections']['what_we_verified'], first['sections']['what_we_did_not_verify']]:
        assert normalized(value) in readme

    live = yaml.safe_load((a/'lab.yaml').read_text())
    assert '明細をすべて満たした注文数を全注文数で割った割合' in live['sections']['problem']
    assert '品目ごとの比の平均ではない' in (a/'method.md').read_text()
    readme = (a/'README.md').read_text()
    for token in ('20,330件', '−0.555', '−0.278', 'NOT OBSERVED', 'NOT TESTED'):
        assert token in readme


def test_inventory_learning_explanations_keep_conditions_and_download_mirrors():
    # These passages are mirrored by each download; other README sections differ.
    mirrors = {
        'deepstock-policy-regularized-inventory-drl': ['why_it_might_work', 'evidence', 'executable_understanding'],
        'constrained-deep-inventory-fbsde': ['problem', 'why_it_might_work', 'executable_understanding', 'what_we_did_not_verify'],
        'diff-projection-feasible-multi-echelon-inventory': ['why_it_might_work', 'executable_understanding'],
        'or-transformer-joint-replenishment': ['problem', 'evidence', 'results'],
        'orpr-or-guided-pretrain-reinforce-inventory': ['executable_understanding'],
        'ra-dfl-risk-aware-decision-focused-inventory': ['executable_understanding'],
    }
    labs = {}
    for slug, sections in mirrors.items():
        source = ROOT / 'papers' / slug
        lab = yaml.safe_load((source / 'lab.yaml').read_text())
        labs[slug] = lab
        readme = normalized((source / 'README.md').read_text())
        for section in sections:
            assert normalized(lab['sections'][section]) in readme
    deep = labs['deepstock-policy-regularized-inventory-drl']['sections']
    assert 'ネットワークの出力は在庫状態によっても変わります' in deep['why_it_might_work']
    assert '在庫が増えるたびに発注を減らしたり、需要が増えるたびに発注を増やしたりするとは限りません' in deep['why_it_might_work']
    fbsde = labs['constrained-deep-inventory-fbsde']['sections']
    assert '共通する区間がなければ実行不能' in fbsde['executable_understanding']
    assert '全制約を満たす発注が存在することは保証していない' in fbsde['what_we_did_not_verify']
    projection = labs['diff-projection-feasible-multi-echelon-inventory']['sections']
    assert '等号になっている制約の組（活性集合）' in projection['why_it_might_work']
    assert '制約が切り替わる点では、通常の微分が常にあるわけではありません' in projection['why_it_might_work']
    ort = labs['or-transformer-joint-replenishment']
    assert '需要と発注の有無を固定' in ort['core_idea']['author_claim']
    assert '出力は計算上の商品表現であり、学習した発注量ではありません' in ort['sections']['results']
    assert 'Labは学習していない自己注意を使い' in ort['sections']['executable_understanding']
    orpr = labs['orpr-or-guided-pretrain-reinforce-inventory']['sections']
    assert 'ほかの候補の平均報酬を引きます' in orpr['executable_understanding']
    assert 'すべての報酬に同じ定数' in orpr['executable_understanding']
    risk = ROOT / 'papers/ra-dfl-risk-aware-decision-focused-inventory/method.md'
    assert '境界に同じ費用が並ぶ場合も、その確率幅に合う重み' in risk.read_text()
    assert '予測モデルが出す `w_i`' in risk.read_text()
    assert '訓練事例全体の費用に固定の `w_out=0.3`' in risk.read_text()


def test_forecast_inventory_batch8_explanations_and_downloads():
    cases = {
        'sabreagent-design-time-inventory': ('problem', 'すべての需要を即時に満たした場合の売上'),
        'invevolve-whitebox-inventory-evolution': ('results', '不確実性を差し引いた信頼下限'),
        'proximal-residual-value-inventory-placement': ('executable_understanding', '一方の拠点への配置量から他方も決まる'),
        'switch-hurdle-intermittent-demand': ('core_idea', 'ゼロ'),
        'scope-coupled-supply-chain-policies': ('executable_understanding', '容量で割った値を整数へ切り上げ'),
        'isomorph-supply-chain-digital-twin': ('executable_understanding', '各日の新規需要のうち、その日のうちに渡せた数量の割合'),
    }
    for slug, (section, explanation) in cases.items():
        source = ROOT / 'papers' / slug
        lab = yaml.safe_load((source / 'lab.yaml').read_text())
        if slug == 'switch-hurdle-intermittent-demand':
            text = lab['core_idea']['author_claim']
            assert '1つの処理ネットワーク（expert）' in text
        else:
            text = lab['sections'][section]
        assert explanation in text
        readme = (source / 'README.md').read_bytes()
        if slug == 'switch-hurdle-intermittent-demand':
            from switch_reader_download_revision import before_switch_reader_download
            # The historical exact-text guard still verifies the old released prose.
            from paper_result_overviews import before_paper_result_overview
            path = f'papers/{slug}/README.md'
            readme = before_switch_reader_download(ROOT, path, before_paper_result_overview(ROOT, path, readme))
        assert normalized(text) in normalized(readme.decode())
    from switch_reader_download_revision import before_switch_reader_download
    method_path = 'papers/switch-hurdle-intermittent-demand/method.md'
    hurdle = before_switch_reader_download(ROOT, method_path, (ROOT / method_path).read_bytes()).decode()
    assert '正の需要が起きる確率の合計で割り直す' in hurdle
    sabre = (ROOT / 'papers/sabreagent-design-time-inventory/method.md').read_text()
    assert '固定したコードの中で、予測の更新や方策パラメータの探索は続く' in sabre
    assert '分位点が下がる場合まで近視眼最適とは主張していない' in sabre


def test_batch9_forecast_metrics_and_decision_boundaries():
    excerpts = {
        'reasoncast-agentic-demand-forecasting': ('method.md', '絶対誤差の総和'),
        'evaluation-choices-forecasting-leaderboard': ('lab.yaml', '符号付きで合計してから絶対値'),
        'exaone-demand-routed-tsfm': ('method.md', '学習用の教師比率'),
        't0-tsfm-forecasting-with-context': ('method.md', '時間・商品をまたいで需要がどう同時に変動するか'),
        'walmart-demand-transfer': ('method.md', '式11は代わりの商品を買う客だけを分母にします'),
        'zalando-sales-event-pricing-forecast-optimize': ('lab.yaml', '比較の分母は、真の期待需要を知るoracle'),
    }
    for slug, (name, text) in excerpts.items():
        source = ROOT/'papers'/slug
        assert text in (source/name).read_text()
        if (source/'README.md').exists() and slug != 't0-tsfm-forecasting-with-context':
            readme = (source/'README.md').read_text()
            if slug == 'exaone-demand-routed-tsfm':
                assert '配分器を学習するための目安' in readme
                assert '学習済みの配分器が履歴から求めた8つの値' in readme
                assert '学習済みの配分器の出力ではありません' in readme
            elif slug == 'reasoncast-agentic-demand-forecasting':
                assert '各日の絶対誤差を足し、実績の合計で割って100を掛けます' in readme
            else:
                assert text in readme
    inv = yaml.safe_load((ROOT/'papers/invevolve-whitebox-inventory-evolution/lab.yaml').read_text())
    assert '配備する方策を選ぶ' in inv['core_idea']['author_claim']
    assert '配備先を選ぶ' not in inv['core_idea']['author_claim']
    reason = ROOT/'papers/reasoncast-agentic-demand-forecasting'
    for name in ['method.md', 'mapping.md', 'README.md']:
        text = (reason/name).read_text()
        assert '過大予測と過小予測は相殺しません' in text
        if name == 'README.md':
            assert '実績の合計で割らないMAEは表示します' in text
        else:
            assert '実績合計で割らないため表示します' in text


def test_batch10_retail_constraints_and_evaluation_scope():
    from paper_result_overviews import before_paper_result_overview

    def historical_text(slug, name):
        path = f"papers/{slug}/{name}"
        data = (ROOT/path).read_bytes()
        if path == "papers/retailbench-long-horizon-store-agents/method.md":
            data = before_paper_result_overview(ROOT, path, data)
        return data.decode()

    expected = {
        'assortment-replenishment-hard-constraints': ('lab.yaml', '商品ごとの棚在庫条件と棚幅の条件'),
        'shelf-placement-options': ('lab.yaml', '取り出し余白は置ける面数の判定に使い'),
        'storewide-shelf-decomposition': ('lab.yaml', '置かなかった商品から移る需要を、採用商品の基礎需要の比で分けた数'),
        'tsfm-sparse-event-ranking': ('lab.yaml', '同点を恣意的に並べ替えて成績を上げることはしない'),
        'wrapped-produce-placement-controlled-trial': ('lab.yaml', '改装する店は無作為に決めておらず'),
        'retailbench-long-horizon-store-agents': ('method.md', '日初の現金で買える整数個数と潜在需要の小さい方'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in historical_text(slug, name)
    for name in ['lab.yaml', 'README.md']:
        text = (ROOT/'papers/tsfm-sparse-event-ranking'/name).read_text()
        assert '需要が発生したかを教師として学ぶ出力部（head）' in text
        assert '同点を恣意的に並べ替えて成績を上げることはしない' in text
    for name in ['method.md', 'README.md', 'mapping.md']:
        text = historical_text('retailbench-long-horizon-store-agents', name)
        assert '日初の現金で買える整数個数と潜在需要の小さい方' in text
        assert '翌日以降は取引も家賃も0' in text


def test_batch11_recommendation_conditions_and_metric_meaning():
    expected = {
        'otto-gbdt-vs-dnn-ltr': ('method.md', '学習時に重みを動かす勾配の大きさまで等しくなるとは限らない'),
        'static-constrained-gr': ('lab.yaml', '許可集合Cのどれかの先頭部分であるときだけ'),
        'tgr': ('lab.yaml', '全階層で正しい枝を選んだ場合だけ到達成功'),
        'unipinrec': ('method.md', 'このマスクと同じ履歴・モデルという条件が、履歴KVを再利用できる理由である'),
        'beyond-scalar-dsi-watchtime': ('lab.yaml', '人工分布の確率で重み付けして平均する'),
        'netflix-counterfactual-observability': ('lab.yaml', '重みの合計で割る'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in (ROOT/'papers'/slug/name).read_text()
    limits = {
        'lab.yaml': '実際のattention演算数や応答時間を測る実験ではない',
        'README.md': 'Transformerの演算回数でも、応答にかかった時間でもありません',
    }
    for name, excerpt in limits.items():
        assert excerpt in (ROOT/'papers/unipinrec'/name).read_text()
        assert '人工分布の確率で重み付けして平均する' in (ROOT/'papers/beyond-scalar-dsi-watchtime'/name).read_text()


def test_batch12_generation_training_and_serving_boundaries():
    expected = {
        'varg-tmall-value-generative-retrieval': ('lab.yaml', '正解だけを予測する従来の損失も残す'),
        'cq-sid-eg-grpo-tmall': ('method.md', '配信中に検索の正解を渡す仕組みではありません'),
        'pushdualgen-kuaishou': ('lab.yaml', '学習時に文面の損失を加えると、共有する重みは更新される。'),
        'hgenpush-kuaishou-heterogeneous-push-gr': ('lab.yaml', '比そのものの算術平均ではなく、幾何平均'),
        'univa-commercial-sid-gar': ('lab.yaml', 'α=0にすると配信時に価値を足さなくなるが、強化学習で更新した生成方策は残る'),
        'flashtrie-gpu-beam': ('lab.yaml', '現在までの候補列に続く枝が辞書にあるときだけ'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in (ROOT/'papers'/slug/name).read_text()
    for name in ['lab.yaml', 'README.md']:
        assert 'その後で必要な場合だけ文面を生成する' in (ROOT/'papers/pushdualgen-kuaishou'/name).read_text()
    flashtrie = ROOT/'papers/flashtrie-gpu-beam'
    assert '前のトークンで次の確率が変わらない非自己回帰' in (flashtrie/'lab.yaml').read_text()
    assert '前のトークンが変わっても、次の位置の確率表は変わりません' in (flashtrie/'README.md').read_text()


def test_batch13_sid_diagnostic_denominators_and_decision_boundaries():
    expected = {
        'understanding-sids-isd': ('method.md', '二つの値を足してから、幅Bで候補を絞る'),
        'quasid-collision-qualified-sid': ('lab.yaml', '商品の組の数に小さな正の値εを加えた数で割ります'),
        'sidinspector-mapping-diagnostics': ('lab.yaml', '全近傍edgeの重み合計で割る'),
        'sidscope-diagnostics': ('method.md', '更新前後に共通するitemのうちコードが変わった割合'),
        'gatesid-coldstart-ranking': ('lab.yaml', '商品ごとの重み付き損失を平均して順位付けの損失へ加える'),
        'glide-spotify-sid': ('method.md', '条件を満たす中で人気度が最も高いエピソードを選びます'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in (ROOT/'papers'/slug/name).read_text()
    inspector = (ROOT/'papers/sidinspector-mapping-diagnostics/method.md').read_text()
    assert '完全なSIDをほかの商品と共有する商品を数え、全商品数で割る' in inspector
    assert '選んだ全商品対の重みの合計で割る' in inspector
    assert '商品を一つずつ同じ重みで集計する' in inspector
    assert '学習用の利用履歴で同じ人の履歴に現れた回数' in inspector
    assert 'Musicalの同じ商品で競わせた結果ではない' in inspector
    assert 'D7の実測は含まない' in inspector
    scope = (ROOT/'papers/sidscope-diagnostics/method.md').read_text()
    assert 'item数から一意のleaf数を引いた差を、それぞれ全item数で割る' in scope


def test_batch14_training_denominators_and_candidate_boundaries():
    expected = {
        'snaplgr-snapchat': ('method.md', '同じSIDの動画から保存する候補を選ぶ段階'),
        'icegr-baidu-intent-generative-retrieval': ('method.md', '正解SIDのlog確率をそのSIDの長さで割る'),
        'gr4ad-ads-generative': ('method.md', '候補数nで取り得る最大の差n−1で割る'),
        'unique-baidu-unified-retrieval-ranking': ('lab.yaml', '一様な場合より使用率の高いコードの距離を大きくし'),
        'unir2-sequence-unify': ('method.md', '前向きの計算ではbase経路の値を使う'),
        'unirec-chain-of-attribute': ('lab.yaml', 'その属性が現れる割合に応じて平均した値'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in (ROOT/'papers'/slug/name).read_text()
    unirec = (ROOT/'papers/unirec-chain-of-attribute/lab.yaml').read_text()
    assert 'すべての生成経路で予測が当たりやすくなることまでは示していない' in (ROOT/'papers/unirec-chain-of-attribute/method.md').read_text()
    assert '商品数の上限ではない' in unirec
    assert '同じ履歴と利用者情報の下では、属性を知らない場合より平均が大きくなることはない' in unirec
    assert '属性がSIDの予測に追加の情報を与えるほど平均は小さくなる' in unirec
    assert '学習時は正解の属性を与えられるのに対し、推論時はモデルが予測する' in unirec
    assert 'ビーム探索が属性の段で正しい候補を落とせば、続くSIDの段でその商品を取り戻せない' in unirec
    unir2 = (ROOT/'papers/unir2-sequence-unify/lab.yaml').read_text()
    assert '調整できる自由度をそろえる' in unir2


def test_batch15_causal_comparisons_and_group_denominators():
    expected = {
        'spotify-incremental-recommendation-causal': ('method.md', 'その群の件数で割り、得られた平均を足す'),
        'linkedin-prediction-to-incrementality': ('lab.yaml', '配信あり・なしの両方を観測できること'),
        'pinterest-causal-retrieval-shopping': ('lab.yaml', '均等割当のこの例で'),
        'sona-yandex-music': ('lab.yaml', '同じ向きに厳密な順位を付けた割合'),
        'uvr-wolt-trial-reorder': ('method.md', '正解を含む各クラスへε/|domain|を配り'),
        'youtube-music-llm-rationales-discovery': ('lab.yaml', '音楽的な特徴や好みとの接点まで正しいとは限らない'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in (ROOT/'papers'/slug/name).read_text()
    for name in ['lab.yaml', 'README.md']:
        assert '同じ向きに厳密な順位を付けた割合' in (ROOT/'papers/sona-yandex-music'/name).read_text()
        assert 'その区分のセッション数で割るとMRRになります' in (ROOT/'papers/uvr-wolt-trial-reorder'/name).read_text()
        assert '配信あり・なしの両方を観測できること' in (ROOT/'papers/linkedin-prediction-to-incrementality'/name).read_text()
    assert '有限個のログで必ず真値に一致するという意味ではない' in (ROOT/'papers/pinterest-causal-retrieval-shopping/method.md').read_text()


def test_batch16_candidate_units_and_conditional_comparisons():
    expected = {
        'angle-tencent-one-step-retrieval': ('method.md', 'kは広告件数ではなく組の数'),
        'igpo-huawei-inventory-grounded-search': ('lab.yaml', 'カタログに該当商品がある要求のうち、システムが商品を一致として返さなかった割合'),
        'sam-d2q-aliexpress-doc2query': ('lab.yaml', '検索語のすべての単語がその商品の集合に含まれるときだけ返す'),
        'case-against-generation-retrieval': ('method.md', '同じ候補集合内で確率分布へ正規化'),
        'ogr-once-generated-ranked': ('method.md', 'その利用者の平均より高く、負なら低い'),
        'lige-gr-meta-listwise': ('method.md', '2本目まで進んだ人がその後も進む確率を掛けた値'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in (ROOT/'papers'/slug/name).read_text()
    for name in ['lab.yaml', 'README.md']:
        assert 'カタログに該当商品がない要求のうち、商品を返して一致したと判断した割合' in (ROOT/'papers/igpo-huawei-inventory-grounded-search'/name).read_text()
        assert '全語一致は、まとまった語句の一致とは異なる' in (ROOT/'papers/sam-d2q-aliexpress-doc2query'/name).read_text()
        from paper_result_overviews import before_paper_result_overview
        path = f'papers/case-against-generation-retrieval/{name}'
        prior = before_paper_result_overview(ROOT, path, (ROOT/path).read_bytes()).decode()
        assert '平均点が低い枝にも最高点の候補があり得る' in prior
    assert '非関連広告を学習全体から捨てるのではなく、関連性の判定には使う' in (ROOT/'papers/angle-tencent-one-step-retrieval/lab.yaml').read_text()


def test_batch17_cascade_comparison_units_and_loss_denominators():
    expected = {
        'gryphon-ilsm': ('lab.yaml', '候補から脱落した正解曲も分母に残す'),
        'gryphon-v2-cascade': ('lab.yaml', '学生が同点なら一致に含めない'),
        'oneranker-ads': ('lab.yaml', '集合内の並び順の一致は測らない'),
        'onetrans-v2-cascade-unification': ('method.md', '同じ目的を持つ候補には同じ点を加えます'),
        'muser-baidu-long-sequence-multi-interest': ('lab.yaml', '分母は異なる組の数ではない'),
        'oxygenrec-v2-idgr': ('lab.yaml', '一致しなかった位置の対数確率も損失に入る'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in (ROOT/'papers'/slug/name).read_text()
    for name in ['method.md', 'README.md']:
        assert '表示より後の行動を隠しても、施策の効果を推定することにはなりません' in (ROOT/'papers/onetrans-v2-cascade-unification'/name).read_text()
    assert '全候補を一つの集合と見なして平均するわけではない' in (ROOT/'papers/gryphon-v2-cascade/lab.yaml').read_text()
    assert 'どの位置も選ばれない経路の損失はゼロになる' in (ROOT/'papers/oxygenrec-v2-idgr/lab.yaml').read_text()


def test_batch18_weighting_diagnostics_and_decision_boundaries():
    expected = {
        'rest-sequence-ranking': ('lab.yaml', '予測値を固定した地点での計算'),
        'tagr-live-sid': ('method.md', '分母は記録の件数ではなく、記録と階層の重みを掛け合わせた値の合計です'),
        'sid-ope-hierarchy': ('lab.yaml', '推定の偏りが消えたことを意味しない'),
        'genpage-netflix-homepage': ('lab.yaml', 'その部分の途中で作品を追加してもスコアを計算し直さない'),
        'agentx-kuaishou': ('method.md', '現時点では採用を決めない'),
        'aura-disney-agentic-rec-diagnosis': ('lab.yaml', '参照先の内容が診断を裏付けるかまでは判定しない'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in (ROOT/'papers'/slug/name).read_text()
    for name in ['lab.yaml', 'README.md']:
        assert 'その部分の途中で作品を追加してもスコアを計算し直さない' in (ROOT/'papers/genpage-netflix-homepage'/name).read_text()
    assert '維持率は同じIDを保った広告の数を広告総数で割り、誤差も広告総数で平均します' in (ROOT/'papers/tagr-live-sid/lab.yaml').read_text()
    assert 'その差を合計して課題数で割る' in (ROOT/'papers/agentx-kuaishou/lab.yaml').read_text()
    assert 'その平方根を取る' in (ROOT/'papers/sid-ope-hierarchy/lab.yaml').read_text()


def test_batch19_experiment_state_and_aggregation_contracts():
    expected = {
        'coral-meta-config-harness': ('lab.yaml', '各設定値と提案値の差を二乗して合計し'),
        'dream-taobao-agentic-control': ('lab.yaml', '等号も呼び出し条件に含む'),
        'pilot-experiment-lifecycle': ('method.md', '施策によって変わった行動で事後的に群を分けない'),
        'auto-recsys-harness': ('lab.yaml', '実行中の別ジョブが後で得る知識は先取りしない'),
        'autolr-dashen': ('lab.yaml', '1試行の中で何度採択しても、この集計では1試行と数えます'),
        'recevolve-autonomous-rec': ('lab.yaml', '同点の負例も正例より前に数える'),
    }
    for slug, (name, excerpt) in expected.items():
        assert excerpt in (ROOT/'papers'/slug/name).read_text()
    for name in ['lab.yaml', 'README.md']:
        assert '各設定値と提案値の差を二乗して合計し' in (ROOT/'papers/coral-meta-config-harness'/name).read_text()
    assert 'IPVの重みとscatter幅を補正し' in (ROOT/'papers/dream-taobao-agentic-control/lab.yaml').read_text()
    assert '全条件を満たしたbucketの割合ではない' in (ROOT/'papers/pilot-experiment-lifecycle/lab.yaml').read_text()
    assert '正例が50位に入らなかった検索は、NDCG@50を0として平均に含めます' in (ROOT/'papers/recevolve-autonomous-rec/lab.yaml').read_text()
    assert '並行ジョブの所要時間を足した値とは異なる' in (ROOT/'papers/auto-recsys-harness/method.md').read_text()
    assert "下表は乱数シードを変えて行った200試行の集計です。" in (ROOT/"papers/autolr-dashen/lab.yaml").read_text()


def test_batch20_harness_denominators_and_intervention_boundaries():
    phrases = {
        'harness-bench': ('lab.yaml', '一つでも欠ければ不合格'),
        'harness-r1': ('method.md', '課題を全てまとめて成功数を割った値ではありません'),
        'harness-zero-distillation': ('lab.yaml', '各領域の率を同じ重みで平均'),
        'multi-harness-rl': ('lab.yaml', '群の全件数で平均し、その平方根'),
        'scaffold-effects-gaia': ('lab.yaml', '上限は初回呼出しを含まず'),
        'intervention-paradox': ('lab.yaml', '実際に観測した整数の件数ではない'),
    }
    from prose_preservation import before_harness_zero_all_full_prose
    for slug, (name, text) in phrases.items():
        relative = f'papers/{slug}/{name}'
        current = (ROOT/relative).read_bytes()
        assert text in before_harness_zero_all_full_prose(ROOT, relative, current).decode()
    root = ROOT/'papers/harness-zero-distillation'
    def prior(name):
        path = f'papers/harness-zero-distillation/{name}'
        return before_harness_zero_all_full_prose(ROOT, path, (root/name).read_bytes()).decode()
    for name in ('lab.yaml', 'README.md'):
        assert '課題を全領域で合算した成功率ではない' in prior(name)
    for name in ('method.md', 'README.md'):
        assert 'その推論文を模倣するようには学習させない' in prior(name)
    for name in ('lab.yaml', 'README.md'):
        assert '成功したタスクはそこで止める' in (ROOT/'papers/scaffold-effects-gaia'/name).read_text()
    method = (ROOT/'papers/intervention-paradox/method.md').read_text()
    assert 'rとdがどちらも定義でき、合計が正' in method and '境界ちょうどでは増減はない' in method
    assert '修正後の報酬から修正前の報酬を引き、同じ課題すべてで平均します' in (ROOT/'papers/harness-r1/lab.yaml').read_text()


def test_batch21_memory_repair_and_cost_aggregation_boundaries():
    phrases = {
        'agent-reasoning-forgetting-externalized-state': ('lab.yaml', '削除は要求列の開始前だけに行う'),
        'agenttether-repair': ('lab.yaml', 'その場合も、ほかの条件は省きません'),
        'execution-state-unlearning': ('method.md', '何問で情報が出たかを表す値ではありません'),
        'revise-recovery': ('lab.yaml', '親の状態や副作用の検査は省かない'),
        'sgc-state-grounded-conditioning': ('lab.yaml', '見送りを挟んだ再提案は数えない'),
        'trajectory-deletion-prefix-cost': ('method.md', '課題ごとの費用比を先に平均した値ではない'),
    }
    from prose_preservation import before_sgc_all_full_prose
    for slug, (name, phrase) in phrases.items():
        relative = f'papers/{slug}/{name}'
        current = (ROOT/relative).read_bytes()
        assert phrase in before_sgc_all_full_prose(ROOT, relative, current).decode()
    for slug in ('agent-reasoning-forgetting-externalized-state', 'sgc-state-grounded-conditioning'):
        relative = f'papers/{slug}/README.md'
        current = (ROOT/relative).read_bytes()
        assert phrases[slug][1] in before_sgc_all_full_prose(ROOT, relative, current).decode()
    assert '実際の言語モデルが同じように振る舞うことを確かめたわけではありません' in (ROOT/'papers/execution-state-unlearning/method.md').read_text()
    assert '介入の再実行や削除の抽選の変動を含まない' in (ROOT/'papers/trajectory-deletion-prefix-cost/method.md').read_text()


def test_batch22_evidence_continuation_and_serving_units():
    phrases = {
        'episem-missing-evidence-recovery': ('method.md', '「上限を超えたことがわからない」は、「上限内だとわかった」とは別'),
        'evopilot-verify-dont-trust-autoresearch': ('lab.yaml', '許可した変更が実際には起きていない場合も拒否'),
        'featurearc-inherited-defects-chain-gates': ('method.md', '一度落ちた実行は、その後の段階に通っても継続率の分母には戻りません'),
        'flashvector-unity-serving-stack-agent': ('lab.yaml', '途中で不合格になれば、以降の判定へ進まない'),
        'grace-meta-ads-gtm-serving': ('method.md', '一つの広告が全条件を満たすとは限りません'),
        'swe-serve-inference-serving-agents': ('lab.yaml', '同じインスタンスに2回送ります'),
        'trace-verifier-brittleness': ('method.md', '同じ名前を何度呼んでも1種類です'),
    }
    for slug, (name, phrase) in phrases.items():
        assert phrase in (ROOT/'papers'/slug/name).read_text()
    assert phrases['swe-serve-inference-serving-agents'][1] in (ROOT/'papers/swe-serve-inference-serving-agents/README.md').read_text()
    from prose_preservation import before_flashvector_all_full_prose
    path = 'papers/flashvector-unity-serving-stack-agent/lab.yaml'
    flash = before_flashvector_all_full_prose(ROOT, path, (ROOT/path).read_bytes()).decode()
    order = ('出力の一致、測定値が有限であること、p99 SLO、全体throughputの退行がないこと、'
             '局所と全体の改善がnoiseを超えることの順')
    assert order in flash
    assert '実traffic replayやagentの実行ではない' in flash
    featurearc = (ROOT/'papers/featurearc-inherited-defects-chain-gates/method.md').read_text()
    assert '分母が0の場合は割合を定義できないので、JSONには `null` を残します' in featurearc
    assert '必要な書き込みを省いた場合は' in (ROOT/'papers/trace-verifier-brittleness/method.md').read_text()


def test_root_readme_catalog_and_validation_scope():
    readme = (ROOT/'README.md').read_text()
    count = len(list((ROOT/'papers').glob('*/lab.yaml')))
    assert f'{count}件のLabと、3件のテーマガイド' in readme
    assert f'全{count}件のLabの読み込み' in readme
    assert (ROOT/'guides/shelf-decisions.md').is_file()
    assert (ROOT/'guides/forecast-to-replenishment.md').is_file()
    assert 'pytestに加えて全サイトのビルドと静的preflight' in readme
    assert '共通閾値・ORPR・予測精度と在庫指標のLab、原稿と事例カードが必要' in readme
    assert '数値・式・出典・比較対象・未検証の範囲は省きません' in readme
    assert '実ブラウザー確認は任意' in readme
    assert '保護設定を変更して回避しません' in readme
