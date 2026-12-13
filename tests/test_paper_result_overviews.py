"""The article summaries report author evidence, not the Lab toy results."""
from html import escape
from pathlib import Path
from igpo_author_overview import before_igpo_author_overview
from apollo_author_overview import before_apollo_author_overview

import yaml
from contextual_accuracy_cost import before_contextual_accuracy_cost

from paper_lab.build import build
from deepstock_traffic_author_overviews import before_deepstock_traffic_author_overview
from music_experiment_overlap import before_overlap
from forecast_critic_reader_09 import before_forecast_critic_reader_09
from paper_result_overviews import (PATHS, READER_SUMMARY_PAPERS, before_paper_result_overview,
                                    before_reader_summary, records)

ROOT = Path(__file__).resolve().parents[1]
EXPECT = {
    'storewide-shelf-decomposition': (
        '店全体で使える棚の横幅が決まっている', '同じカテゴリの別の商品', '棚の補充にかかる費用',
        '18条件', '30商品', '棚幅110 cm', '棚幅70 cmの場合の約69倍', '16条件', '0.10〜0.29秒',
        '前半の計算は入っていません', '棚の高さや店内での置き場所は決めず', '実店舗で棚を変えた後の売上や利益を報告していません',
    ),
    'deepstock-policy-regularized-inventory-drl': (
        '手元の在庫と入荷予定の合計', '商品ごとの履歴5万件', '5,000件', '学習設定を各方式で10通り',
        '発注量を直接出す方式', '10.10ポイント低く', '6.13日短く',
        '2025年4月', '海外商品で約1日', '国内商品で約2日', '欠品率の差は明確ではありませんでした',
        '実際の運用で新旧の方式を同時に試した結果ではありません',
    ),
    'dream-taobao-agentic-control': (
        '推薦モデルを置き換えず', '既定の設定に戻ります', '推薦経由の商品詳細ページへの訪問数',
        '2.06%', '0.88%', '訪問数は2.71%', '取引額は1.31%', '同じ従来方式との比較',
        '足し合わせられません', '元の訪問数や取引額を公表していない',
    ),
    'invevolve-whitebox-inventory-evolution': (
        '同じ需要のシナリオ', '費用削減の信頼上限', '比較に使ったルールを使います',
        '100日', 'その後の30日', '13件', '25件', '365日分', '30件中20件',
        '費用が下がった20件だけの平均', '実店舗でルールを変更して削減額を測ったわけではありません',
    ),
    'intervention-paradox': (
        '1,372ステップ', 'AUROCは0.936', '介入後の成功率ではありません',
        '直前の行動を取り消して', '行動は変えずに警告を加える',
        '100課題', '64%から38%', '202課題', '5.8%から8.6%',
        '14.7%から13.4%', '実サービスの結果ではありません',
    ),
    'otto-gbdt-vs-dnn-ltr': (
        '候補ごとの点数', '上位15件', '六つの構成', 'クリックの順位指標はすべて',
        '注文の順位指標は五つで下がり', '表の表示精度', '1.48%',
        '8週間', '1.86%', '0.56%', '販売点数は同程度', '利益が増えたかは分かりません',
    ),
    'ra-dfl-risk-aware-decision-focused-inventory': (
        '7,947件', '1グループ・1期間当たり', '4.903', '4.721', '3.7%減', '5.380', '9.7%増',
        'Stallion', '平均費用の差は明確ではありませんでした', '高い方10%',
        '過去の販売数を需要の代わり', '実店舗で在庫の配り方を変えて費用を測ったわけではありません',
    ),
    'univa-commercial-sid-gar': (
        '上位100件', '37.04%', '300万から8,000万', '4.1 GFLOPsから23.2 GFLOPs',
        '2026年3月7日から11日', 'WeChat Channels', '1.03%', '1.50%',
        'どちらか片方の効果は分かりません', '初版に5%', '第2版に20%',
    ),
    'flashtrie-gpu-beam': (
        '8億件', '両方式とも1,000', '46.3 ms', '1.9 ms', '76.7 ms', '3.3 ms',
        'モデルの推論時間は含まれません', '16日間', 'ビーム幅200', '幅600',
        '約25 msから17 ms', '英語の検索で0.71%', '英語以外の検索で0.68%',
        'どちらが収益差にどれだけ寄与したかは分かりません', '辞書全体が1台のGPUのメモリ',
    ),
    'query-prefix-reuse': (
        '44,225件', '検索語を一つずつ同じ重み', '81.99%', '85.82%', '117.00 ms', '71.45 ms',
        '一度に1回の検索', '未準備の検索語が混ざる本番全体の速度ではありません',
        'トラフィックの10%ずつ', '14日間', '1,000件当たりの広告収益は相対で1.05%',
        'クリック率は0.93%', '注文数は0.78%', '増加を確認できたとは言えません',
    ),
    'sona-yandex-music': (
        '最大8,192件', '直近2,048件', '各群に15%', '7日間', '総再生時間が相対で6.30%',
        'Active Usersと呼ぶ主指標も4.53%', '利用者を数える条件の記載がありません',
        '全利用者にはまだ展開していません', '履歴を長くしたことだけの効果は分かりません',
    ),
    'evopilot-verify-dont-trust-autoresearch': (
        '約37日間', '途中からEvoPilot', '22ポイント', '評価器は3,000件を残して',
        '再採点の効果とは認めませんでした', '学習済みのモデルと最終出力3,000件',
        '候補6,000件を再採点', '3.20ポイント', '7日間の本番A/Bテスト',
        '米国とカナダ', '再採点なしの方式より相対で0.66%', '開発が速くなるかは測っていません',
    ),
    'unipinrec': (
        '後段の精密な順位付けは変えていません', '0.95%', '0.08%', '0.91%', '1.72%',
        '11.1%', '63.6%', '109.1%', '6.7%長く', '後者は利用者向けの試験には使っていません',
    ),
    'lige-gr-meta-listwise': (
        '7日間', '1.14%', '0.72%', '0.52%減', '0.05%増', '0.69%増',
        '基本構成に対する別々の比較', 'p<0.001を示す印がありません',
    ),
    'agentx-kuaishou': (
        '374案のうち100案', '10件が導入候補', '12件', '1.5件', '0.0623%', '0.0167%',
        '2.7%', '5.1%', '無作為に割り付けた比較ではありません', '別の実験',
        '214件', '180件のうち104件', '簡略化したKuaishouの順位付けモデル',
        '22件', '5件のうち2件', '実際の配信で使うモデルにも勝ったとは言えません',
    ),
    'isomorph-supply-chain-digital-twin': (
        '29件', '24件', '7日前', '幾何平均', '0.828', '2.228', '1.473', '0.721',
        '0.725', '0.732', 'どの補充ルールが優れているかはこの比較では分かりません',
    ),
    'youtube-music-llm-rationales-discovery': (
        '2週間', '従来の定型文を使う方式', '22.43%', '16.93〜27.93%', '8.07%', '0.90〜15.24%',
        '理由文だけを外す', '反応に明確な差は出ませんでした',
        '発見の指標はどちらの機能を外しても下がりました', '効果量や信頼区間は論文に載っていません',
    ),
    'discounted-perishables-forecast': (
        '676店舗', '値引き品が1個も売れなかった', '1,077品目', '92.2%', '0.41個',
        '係数を推定できた1,130品目のうち1,044品目', '総販売数にも含まれます',
        'どちらの集計からも値引きで増えた販売数は分かりません',
    ),
    'stockout-data-debt': (
        '2日間', '0.1225', '約0.07248', '人工例の費用', '同じ30組', '27通り',
        '余分な費用の上限は9設定', '実験で設定した需要分布', '3設定で上がりました',
        '実店舗で発注を変えた効果は測っていません',
    ),
    'whole-foods-shelf': (
        'Whole Foods Market', '商圏と店舗の特徴', '実際に面積を変えて測った差ではありません',
        '長期効果を調べた詳しい結果', '別々に試算', '比較の基準にした方法', '7.5%', '6.7%',
        '粗利が増えた割合でもありません', '具体的な方法と対象店舗数',
    ),
    'onetrans-v2-cascade-unification': (
        '利用者を無作為に半分ずつ', '大型のOneTrans-V2', '利用者当たりの流通取引額（GMV）は9.74%',
        '同じハードウェア予算', 'リクエスト数は3.2倍', '従来の275 GFLOPsから大型版の662 GFLOPs',
        '1件の計算が軽くなったわけではありません', '履歴の共有だけの効果は分かりません',
    ),
    'ono-inventory-forecast-selection': (
        '120系列', '85,056', '85,093', '約0.04%', '発注費用を424',
        '欠品費用は401増えました', '差は明確ではありませんでした',
        '720ケース', '1.74%', '0.54%', '実店舗の発注を変えたとき',
    ),
    'hasterad-retail-substitution': (
        '195商品', '100回', '商品1品を取り扱う固定費',
        '9.8%', '17.8%', '10.9%', '16.5%', '99.6%',
        '実店舗で品ぞろえを変更した効果ではありません',
    ),
    'apollopfn': (
        'モデルの重みは更新しません', '12条件中11条件', '約5.7%', 'TabPFN-TS',
        '2.088', '2.599', '1.275', '1.251', '10条件のうち3条件', '0.110から0.106',
        '0.135から0.126', '販促による増収や発注費用の削減ではありません',
    ),
    'contextual-deconvolution': (
        '在庫シミュレーション', '同じ販促予定', '補充にかかる時間は7日', '1個10ドル',
        '4組の平均', '0.80%', '11.05%', '1,000商品、表3では100商品',
        '4.82ドル', '4.01ドル', '8.93ドル', '9.56ドル', '約2割', '17〜25%', 'Favorita',
    ),
    'forecast-critic': (
        '半分ずつ', '0.88', '専門家1人が0.97', '次の販促日の予測には増加がない',
        '過去120日間', '次の28日間', '同じ1,000件', '89件', '393件', '0.3417', '0.2624',
        '少なくとも10%', '予測を修正すると精度が上がるかまでは調べていません',
    ),
    'beyond-scalar-dsi-watchtime': (
        '9種類の手法', '1.9〜8.5%', '同じ予測モデルを固定', '27個の要約値',
        '110%', '0.8752から0.8792', '90%以上', '3種類のうち2種類で下がりました',
        '実際に推薦を切り替えて視聴時間が変わったかは調べていません',
    ),
    'evaluation-choices-forecasting-leaderboard': (
        '技術サービスの取引額', '19手法中2位', '25手法中23位', '1,887の事業者',
        '同じ8時点', '買い手別で17位', '全店合計で1位', '組み合わせごとでは7位',
    ),
    'scope-coupled-supply-chain-policies': (
        '工程ごとに別々の基準で学習', '90日間', '91日間', '18のシナリオ',
        '288,973.15', '293,547.12', '1.58%', '42.7%', '実現利益',
    ),
    'proximal-residual-value-inventory-placement': (
        'どの拠点の取り分も減らない', '500回', '0.201%', '12.716%',
        '5.0%', '0.950', '実際の物流網で運用を切り替えた結果ではありません',
    ),
    'sim2real-policy-conditioned-inbound-forecast': (
        '新ルール導入後の入荷実績', '15.2%から13.2%', '28.1%から9.4%',
        '9.4%から6.9%', '差に対する信頼区間', '受け入れ枠の超過や欠品',
    ),
    'rest-sequence-ranking': (
        'TikTok Shop Ads', '1週間', '履歴を処理する部分だけ', '50ミリ秒以内',
        '1.31%', '11.93%', '売上の増加率ではありません',
    ),
    'igpo-huawei-inventory-grounded-search': (
        '14日間', '対照群', '各群500件ずつ', '計1,000件',
        '3.17%', '38.9%', '同時に加えた',
        '4週間後', '3,000件', '30.6%から4.8%', '60.8%から15.2%', '49.4ミリ秒', '185.8ミリ秒',
    ),
}


def test_author_test_and_comparator_are_visible_without_lab_instructions(tmp_path):
    build(ROOT, site_dir=tmp_path)
    assert records(ROOT).keys() == PATHS
    for slug, tokens in EXPECT.items():
        path = f'papers/{slug}/lab.yaml'
        raw = (ROOT / path).read_bytes()
        prior = before_paper_result_overview(ROOT, path, raw)
        # Compare the original overview-only revision after undoing the exact
        # later evidence amendment. The published overview is still checked.
        from scope_planning_reader import before_scope_planning_reader
        from ono_inventory_reader_03 import before_ono_inventory_reader_03
        from vn2_diagram_08 import before_vn2_diagram_08
        from proximal_cost_comparators import before_proximal_cost_comparators
        from prose_preservation import before_wholefoods_paper_simulation_scope
        latest_before = before_wholefoods_paper_simulation_scope(ROOT, path, raw)
        latest_before = before_proximal_cost_comparators(ROOT, path, latest_before)
        latest_before = before_vn2_diagram_08(ROOT, path, latest_before)
        latest_before = before_ono_inventory_reader_03(ROOT, path, latest_before)
        latest_before = before_contextual_accuracy_cost(ROOT, path, before_scope_planning_reader(ROOT, path, latest_before))
        latest_before = before_igpo_author_overview(ROOT, path, latest_before)
        latest_before = before_apollo_author_overview(ROOT, path, latest_before)
        latest_before = before_deepstock_traffic_author_overview(ROOT, path, latest_before)
        archived = before_reader_summary(ROOT, path, latest_before)
        archived = before_forecast_critic_reader_09(ROOT, path, archived)
        after, before = map(yaml.safe_load, (before_overlap(ROOT, path, archived), prior))
        overview = after['sections'].pop('overview')
        assert overview == yaml.safe_load(archived)['sections']['overview']
        published_overview = yaml.safe_load(raw)['sections']['overview']
        if slug in READER_SUMMARY_PAPERS:
            current = yaml.safe_load(raw)
            previous = yaml.safe_load(archived)
            if slug == 'evaluation-choices-forecasting-leaderboard':
                assert current['summary'] == previous['summary']
            else:
                assert current['summary'] != previous['summary']
            assert current['summary'] in (tmp_path / 'index.html').read_text()
            current['summary'] = previous['summary']
            current['sections']['overview'] = previous['sections']['overview']
            assert current == previous
            readme = (tmp_path / 'downloads' / slug / 'README.md').read_text()
            assert published_overview in readme
        if slug in READER_SUMMARY_PAPERS | {'forecast-critic', 'deepstock-policy-regularized-inventory-drl', 'apollopfn', 'igpo-huawei-inventory-grounded-search', 'contextual-deconvolution', 'scope-coupled-supply-chain-policies', 'ono-inventory-forecast-selection', 'proximal-residual-value-inventory-placement', 'whole-foods-shelf'}:
            assert overview != published_overview
        else:
            assert overview == published_overview
        assert overview != before['sections'].pop('overview')
        if slug == 'univa-commercial-sid-gar':
            revised_evidence = after['sections'].pop('evidence')
            original_evidence = before['sections'].pop('evidence')
            prior_heading = '### 同じ探索幅で何本の有効な経路が残ったか'
            assert revised_evidence.split(prior_heading, 1)[1] == original_evidence.split(prior_heading, 1)[1]
            assert '対照で300万・4.1 GFLOPs' in revised_evidence
            assert '構成で6,200万・8.5 GFLOPs' in revised_evidence
            assert '完全版で8,000万・23.2 GFLOPs' in revised_evidence
        if slug in {
            'forecast-critic', 'contextual-deconvolution', 'whole-foods-shelf',
            'vn2-stockout-catboost', 'otto-gbdt-vs-dnn-ltr', 'rest-sequence-ranking', 'apollopfn', 'glide-spotify-sid',
        }:
            link = f'[論文の概要と再実行の手順をダウンロード](../downloads/{slug}/README.md)'
            revised_implementation = after['sections'].pop('implementation')
            original_implementation = before['sections'].pop('implementation')
            assert revised_implementation == original_implementation + '\n\n' + link
        assert after == before
        html = (tmp_path / 'papers' / f'{slug}.html').read_text()
        section = html.split('<section id="overview"', 1)[1].split('</section>', 1)[0]
        if slug in ('invevolve-whitebox-inventory-evolution', 'dream-taobao-agentic-control', 'deepstock-policy-regularized-inventory-drl', 'storewide-shelf-decomposition', 'contextual-deconvolution', 'scope-coupled-supply-chain-policies'):
            import re
            from html import unescape

            links = {
                'scope-coupled-supply-chain-policies': ('https://arxiv.org/html/2607.28488v1#S3',),
                'contextual-deconvolution': (
                    'https://arxiv.org/html/2607.25664v1#S4.T6',
                    'https://arxiv.org/html/2607.25664v1#S4.F2',
                ),
                'invevolve-whitebox-inventory-evolution': (
                    'https://arxiv.org/html/2605.00369v4#S5.SS1',
                    'https://arxiv.org/html/2605.00369v4#S5.SS2',
                ),
                'storewide-shelf-decomposition': ('https://dergipark.org.tr/tr/download/article-file/4435791#page=9',),
                'deepstock-policy-regularized-inventory-drl': ('https://arxiv.org/pdf/2603.19621v1',),
                'dream-taobao-agentic-control': ('https://arxiv.org/html/2608.09408v3#S5.SS1',),
            }
            for url in links[slug]:
                assert f'href="{url}"' in section
            rendered = unescape(re.sub(r'<[^>]+>', '', section))
            assert all(re.sub(r'\[([^]]+)\]\(https://[^)]+\)', r'\1', paragraph) in rendered
                       for paragraph in published_overview.split('\n\n'))
        else:
            assert all(escape(p, quote=False) in section for p in published_overview.split('\n\n'))
        if slug == 'evaluation-choices-forecasting-leaderboard':
            assert all(token in overview for token in tokens)  # Exact historical overview.
            assert all(token in published_overview for token in ('625組', '16位', '0.02', '5,832件', '差の54.6%', '54%を埋め'))
        elif slug == 'scope-coupled-supply-chain-policies':
            assert all(token in overview for token in tokens)  # Exact historical overview.
            assert all(token in published_overview for token in
                       ('90日ずつ', '91日ずつ', '18のシナリオ', '約0.026%', '1.58%', '42.7%', '実現利益や欠品を測ったわけではありません'))
        elif slug == 'whole-foods-shelf':
            assert all(token in overview for token in tokens)
            assert all(token in published_overview for token in (
                '面積の上限', 'どこに置くかではなく', '試算上の売上は改装案で7.5%、新店案で6.7%',
                'この差は利益の差ではありません', '基準手法や対象店舗数',
                '売場を変えた後に測った売上は載っていません',
            ))
        else:
            assert all(token in published_overview for token in tokens)
        assert not any(x in section for x in ('Labでは', '小実験', 'スライダー'))
        assert (tmp_path / 'downloads' / slug / 'lab.yaml').read_bytes() == raw
    slug = 'storewide-shelf-decomposition'
    path = f'papers/{slug}/README.md'
    raw = (ROOT / path).read_bytes()
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    assert raw.decode().split('## 論文の概要\n\n', 1)[1].split('\n\n## 教材の前提', 1)[0] == overview
    slug = 'deepstock-policy-regularized-inventory-drl'
    path = f'papers/{slug}/README.md'
    raw = (ROOT / path).read_bytes()
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    assert raw.decode().split('## 論文の概要\n\n', 1)[1].split('\n\n## 問題設定', 1)[0] == overview
    slug = 'dream-taobao-agentic-control'
    path = f'papers/{slug}/README.md'
    raw = (ROOT / path).read_bytes()
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    assert raw.decode().split('## 論文の概要\n\n', 1)[1].split('\n\n一次資料：', 1)[0] == overview
    slug = 'agentx-kuaishou'
    agentx_readme = f'papers/{slug}/README.md'
    raw = (ROOT / agentx_readme).read_bytes()
    assert before_paper_result_overview(ROOT, agentx_readme, raw) != raw
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    assert raw.decode().split('## 概要\n\n', 1)[1].split('\n## ', 1)[0].strip() == overview
    slug = 'lige-gr-meta-listwise'
    lige_readme = f'papers/{slug}/README.md'
    raw = (ROOT / lige_readme).read_bytes()
    assert before_paper_result_overview(ROOT, lige_readme, raw) != raw
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    reader = raw.decode()
    assert reader.count('\n## 概要\n') == 1
    assert reader.index('## 概要') < reader.index('## 実行')
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    assert reader.split('## 概要\n\n', 1)[1].split('\n\n優先度：', 1)[0] == overview
    slug = 'unipinrec'
    raw = (ROOT / f'papers/{slug}/README.md').read_bytes()
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    assert raw.decode().split('## 概要\n\n', 1)[1].split('\n\n[原論文', 1)[0] == overview
    slug = 'evopilot-verify-dont-trust-autoresearch'
    path = f'papers/{slug}/README.md'
    raw = (ROOT / path).read_bytes()
    assert before_paper_result_overview(ROOT, path, raw) != raw
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    reader = raw.decode()
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    assert reader.split('## 論文の概要\n\n', 1)[1].split('\n\n[原論文', 1)[0] == overview
    assert 'Labの例では' not in overview
    assert 'どちらも3,000件を残し' in reader.split('## 人工例を動かす', 1)[1]
    slug = 'sona-yandex-music'
    path = f'papers/{slug}/README.md'
    raw = (ROOT / path).read_bytes()
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    reader = raw.decode()
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    assert reader.split('## 論文の概要\n\n', 1)[1].split('\n\n## 研究チーム', 1)[0] == overview
    assert '120件' not in overview and '120件' in reader.split('## 合成例を実行する')[1]
    slug = 'query-prefix-reuse'
    path = f'papers/{slug}/README.md'
    raw = (ROOT / path).read_bytes()
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    reader = raw.decode()
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    assert reader.split('## 論文の概要\n\n', 1)[1].split('\n\n一次資料：', 1)[0] == overview
    assert '16個の葉' not in overview and '16個の葉' in reader.split('## PythonとJavaScript')[1]
    slug = 'flashtrie-gpu-beam'
    path = f'papers/{slug}/README.md'
    raw = (ROOT / path).read_bytes()
    assert before_paper_result_overview(ROOT, path, raw) != raw
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    reader = raw.decode()
    assert reader.split('## 論文の概要\n\n', 1)[1].split('\n\n一次資料：', 1)[0] == overview
    assert '2つの位置' not in overview and '2つの位置' in reader.split('## 人工例を実行する')[1]
    slug = 'univa-commercial-sid-gar'
    raw = (ROOT / f'papers/{slug}/README.md').read_bytes()
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    reader = raw.decode()
    assert reader.split('## 論文の概要\n\n', 1)[1].split('\n\n一次資料：', 1)[0] == overview
    assert '2段の探索木' not in overview and '2段の探索木' in reader.split('## 検証の範囲')[1]
    slug = 'ra-dfl-risk-aware-decision-focused-inventory'
    path = f'papers/{slug}/README.md'
    raw = (ROOT / path).read_bytes()
    assert before_paper_result_overview(ROOT, path, raw) != raw
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    reader = raw.decode()
    assert reader.split('## 論文の概要\n\n', 1)[1].split('\n\n## 問題設定', 1)[0] == overview
    assert '人工例' not in overview and '1,456通り' in reader.split('## Labの人工例')[1]
    slug = 'intervention-paradox'
    path = f'papers/{slug}/README.md'
    raw = (ROOT / path).read_bytes()
    assert before_paper_result_overview(ROOT, path, raw) != raw
    assert (tmp_path / 'downloads' / slug / 'README.md').read_bytes() == raw
    overview = yaml.safe_load((ROOT / f'papers/{slug}/lab.yaml').read_bytes())['sections']['overview']
    reader = raw.decode()
    assert reader.split('## 論文の概要\n\n', 1)[1].split('\n\n一次資料：', 1)[0] == overview
    assert '50課題' not in overview and '50課題' in reader.split('## 検証の範囲')[1]
    ono_readme = 'papers/ono-inventory-forecast-selection/README.md'
    raw = (ROOT / ono_readme).read_bytes()
    assert before_paper_result_overview(ROOT, ono_readme, raw) != raw
    assert (tmp_path / 'downloads/ono-inventory-forecast-selection/README.md').read_bytes() == raw
    previous_reader = before_ono_inventory_reader_03(ROOT, ono_readme, raw).decode()
    assert all(token in previous_reader for token in ('表2と表7では集計する条件が異なります',
                                                      '10回のうち9回', '6回に減ります', '数量充足率は96%'))
    assert all(token in raw.decode() for token in ('表2と表7では集計条件が異なる',
                                                  '欠品のなかったサイクルは9回', '6回に減ります',
                                                  '数量で数えた充足率は96%'))


def test_hasterad_distinguishes_the_two_synthetic_comparisons():
    report = yaml.safe_load((ROOT / 'papers/hasterad-retail-substitution/lab.yaml').read_text())
    _, observed, pooled, individual = report['sections']['overview'].split('\n\n')
    assert '代わりに買ったかは確認できません' in observed
    assert '54店舗の週次データをまとめて' in pooled
    assert 'Best Simpleで17.8%' in pooled and '平均9.8%' in pooled
    assert '店舗ごとに推定' in individual
    assert '欠品が分かる日次データ' in individual and '10.9%' in individual
    assert '両方に週次データを使った場合は16.5%' in individual
    assert 'Flat MNLでは99.6%' in individual
    assert '9.8%' not in individual and '10.9%' not in pooled
