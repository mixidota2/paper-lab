"""Keep the original 8 October snapshot and expose its complete reading copy."""

from collections import Counter
import hashlib
from pathlib import Path
import re
import subprocess

import pytest

from research_notes_reader_revision import (
    README,
    RESEARCH_QUESTIONS_NEW,
    RESEARCH_QUESTIONS_OLD,
    before_batch_index,
    before_research_questions_link,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research-data"
ORIGINAL = DATA / "research-questions-2026-10-08.md"
READABLE = DATA / "research-questions-2026-10-08-readable.md"


def test_index_exposes_both_versions_and_reverses_only_reviewed_edit():
    current = before_batch_index(ROOT, (ROOT / README).read_bytes())
    prior = before_research_questions_link(ROOT, current)
    assert prior.replace(RESEARCH_QUESTIONS_OLD, RESEARCH_QUESTIONS_NEW, 1) == current
    for path in (ORIGINAL, READABLE):
        assert f"]({path.name})".encode() in current
        assert path.is_file()
    for unexpected in (current + b" ", current + RESEARCH_QUESTIONS_NEW, prior):
        with pytest.raises(AssertionError):
            before_research_questions_link(ROOT, unexpected)


def test_readable_copy_contains_all_questions_and_sources():
    original, readable = (path.read_text() for path in (ORIGINAL, READABLE))
    anchors = r'<a id="([^"]+)">'
    headings = r'^## (.+)$'
    identifiers = r'\b\d{4}\.\d{5}(?:v\d+)?\b'
    assert re.findall(anchors, readable) == re.findall(anchors, original)
    assert len(re.findall(anchors, readable)) == 8
    assert re.findall(headings, readable, re.M) == re.findall(headings, original, re.M)
    def printed_ids(text):
        return Counter(re.findall(identifiers, re.sub(r'\]\(https://[^)\n]+\)', ']', text)))
    previous = before_history_review(before_forecast_review(before_latent_review(before_placement_review(before_modularity_review(before_harness_review(readable.encode())))))).decode()
    assert printed_ids(previous) == printed_ids(original)
    # The December rewrite lists each source once instead of repeating two IDs.
    # 2609.38999 was present in the archive but followed Japanese text without
    # a word boundary. It is now shown as an explicitly labeled source link.
    assert printed_ids(readable) + Counter({"2608.11015": 1, "2609.23677": 1}) == (
        printed_ids(original) + Counter({"2609.38999": 1})
    )
    _, original_history, _ = split_history(original.encode())
    _, readable_history, _ = split_history(readable.encode())
    def source_ids(body):
        return set(re.findall(rb"(?<![0-9])\d{4}\.\d{5}(?![0-9])", body))
    assert source_ids(original_history) == source_ids(readable_history)
    assert "後日のLab" in readable
    assert "容量価格のペナルティは含みません" in readable


def test_december_source_review_leaves_the_historical_copy_and_other_topics_unchanged():
    base = "d298d909cf006ffac768f3b9ff77e6632a67fa19"
    original = ORIGINAL.read_bytes()
    prior = subprocess.check_output(
        ["git", "show", f"{base}:{READABLE.relative_to(ROOT)}"], cwd=ROOT
    )
    new = READABLE.read_bytes()
    start = b'<a id="thread-generative-rec-vs-retrieval"></a>'
    end = b'<a id="thread-when-complex-ranking-is-worth-it"></a>'

    assert original == subprocess.check_output(
        ["git", "show", f"{base}:{ORIGINAL.relative_to(ROOT)}"], cwd=ROOT
    )
    assert prior.split(start)[0] == new.split(start)[0]
    assert prior.split(end)[1] == before_ranking_review(before_history_review(before_forecast_review(before_latent_review(before_placement_review(before_modularity_review(before_harness_review(new))))))).split(end)[1]
    old_section, new_section = (raw.split(start)[1].split(end)[0] for raw in (prior, new))
    assert old_section != new_section
    assert hashlib.sha256(new_section).hexdigest() == "a3ac8b625ee715851bcd1362b91eccbc8b91c1118cfcecf65b8775421ed40d01"
    assert Counter(re.findall(rb"\b\d{4}\.\d{5}(?:v\d+)?\b", prior)) == Counter(
        re.findall(rb"\b\d{4}\.\d{5}(?:v\d+)?\b", original)
    )

    section = new_section.decode()
    for phrase in (
        "89 msは、新方式の候補取得サービス",
        "投稿者のコードと動画の一段目のコード",
        "二つの経路が後段へ渡すものは、どちらも動画",
        "HiGRとOGRも、あらかじめコンテンツに付けた階層型のコードを使います",
        "利用者当たりのGMVが9.74%",
        "同じハードウェア予算で三段階すべてを終えた",
    ):
        assert phrase in section


RANKING_START = b'<a id="thread-when-complex-ranking-is-worth-it"></a>'
RANKING_END = b'<a id="thread-user-history-context-design"></a>'


def without_ranking_body(data):
    prefix, body = data.split(RANKING_START)
    section, suffix = body.split(RANKING_END)
    return prefix, section, suffix


def before_ranking_review(new):
    previous = subprocess.check_output(
        ["git", "cat-file", "blob", "00e75fdb323e60a3e3bbf34ec953b40149ca51a0"], cwd=ROOT
    )
    assert hashlib.sha256(previous).hexdigest() == (
        "e94c89a91b97851957fbb1e14622c7e48f721f5e396c1a145e78624a79db3cae"
    )
    prefix, section, suffix = without_ranking_body(new)
    old_prefix, old_section, old_suffix = without_ranking_body(previous)
    assert prefix == old_prefix
    assert suffix == old_suffix
    assert section != old_section
    assert hashlib.sha256(section).hexdigest() == "c4b6cd3a51eb6bb49ebe7c13fdae24a00045860e66354c2edcf7af60c591938e"
    return prefix + RANKING_START + old_section + RANKING_END + suffix


def test_ranking_review_distinguishes_policy_scope_and_result():
    new = READABLE.read_bytes()
    before_ranking_review(before_history_review(before_forecast_review(before_latent_review(before_placement_review(before_modularity_review(before_harness_review(new)))))))
    _, section, _ = without_ranking_body(new)
    section = section.decode()
    for claim in (
        "11件のA/Bテストの実測値とログからの推定値",
        "同じモデルで推薦後の再生確率だけを使う群",
        "95%信頼区間は−0.86〜+0.21%",
        "呼ばない場合との差を使う方式とは別です",
        "呼び出しが約40%減った群",
        "従来方式と8週間比べると",
        "7.20%は仕組み全体の比較",
        "0.8752から0.8792",
        "3種類のデータのうち2種類で下がりました",
        "利用者当たりの流通取引総額（GMV）が9.74%",
        "知識蒸留だけの効果や、追加の開発・運用費を差し引いた効果ではありません",
    ):
        assert claim in section

HISTORY_START = RANKING_END
HISTORY_END = b'<a id="thread-tabular-vs-neural-forecasting"></a>'


def split_history(data):
    prefix, body = data.split(HISTORY_START)
    section, suffix = body.split(HISTORY_END)
    return prefix, section, suffix


def before_history_review(new):
    previous = subprocess.check_output(
        ["git", "cat-file", "blob", "41e9197b2792e45d3f2efd33cac93ecde5334f24"], cwd=ROOT
    )
    assert hashlib.sha256(previous).hexdigest() == (
        "bc6d68de24528be6ba7adfe3c3d54a40705e742be41399ed492af0b0810bd99f"
    )
    prefix, section, suffix = split_history(new)
    old_prefix, old_section, old_suffix = split_history(previous)
    assert prefix == old_prefix
    assert suffix == old_suffix
    assert section != old_section
    assert hashlib.sha256(section).hexdigest() == (
        "6ef91b9d2985b063bd7f20ecbe6b79210b77c9957dff63cb5ca9b8d8fe909b7f"
    )
    return prefix + HISTORY_START + old_section + HISTORY_END + suffix


def test_history_review_distinguishes_online_retrieval_and_offline_profiling():
    new = READABLE.read_bytes()
    before_history_review(before_forecast_review(before_latent_review(before_placement_review(before_modularity_review(before_harness_review(new))))))
    _, section, _ = split_history(new)
    section = section.decode()
    for claim in (
        "候補には、従来のIDのベクトルに加え",
        "後段の順位付けと候補の混ぜ方を変えず",
        "日次アクティブ利用者が0.26%、セッション時間の合計が0.89%",
        "履歴の圧縮だけを変えた比較ではありません",
        "履歴全体と直近部分から作った二つのプロフィール",
        "学習期間と評価期間で見た作品が一つも重ならなかった1,761人",
        "9.5%高くなりました",
        "全員の上位候補に現れた作品の範囲は狭まり、人気作品に寄りました",
        "推薦する前に誰をどちらの方式へ振り分けるかは、検証していません",
        "約2,000件を使う構成などを、実験5で8,192件を使う最終構成を",
        "数字の差から履歴件数だけの効果は分かりません",
    ):
        assert claim in section


FORECAST_START = HISTORY_END
FORECAST_END = b'<a id="thread-observed-sales-vs-latent-demand"></a>'


def split_forecast(data):
    prefix, body = data.split(FORECAST_START)
    section, suffix = body.split(FORECAST_END)
    return prefix, section, suffix


def before_forecast_review(new):
    previous = subprocess.check_output(
        ["git", "cat-file", "blob", "3cf65f2718fbefec557da99eb799d4029e4680bf"], cwd=ROOT
    )
    assert hashlib.sha256(previous).hexdigest() == (
        "880d6624e02b23fcc135b45b3aec4a50c0c41d5c192ad8eb3637e0b68f39c7be"
    )
    prefix, section, suffix = split_forecast(new)
    old_prefix, old_section, old_suffix = split_forecast(previous)
    assert prefix == old_prefix
    assert suffix == old_suffix
    assert section != old_section
    assert hashlib.sha256(section).hexdigest() == "78cd03ace36dcfd4fac603745f5bd44774bea2334fcbbebbaa4c2ba933dad83c"
    return prefix + FORECAST_START + old_section + FORECAST_END + suffix


def test_forecast_review_separates_input_scope_scoring_and_inventory_outcomes():
    new = READABLE.read_bytes()
    previous = before_forecast_review(before_latent_review(before_placement_review(before_modularity_review(before_harness_review(new)))))
    _, section, _ = split_forecast(new)
    _, old_section, _ = split_forecast(previous)
    identifiers = rb"(?<![0-9])\d{4}\.\d{5}(?![0-9])"
    assert set(re.findall(identifiers, section)) == set(re.findall(identifiers, old_section))
    for claim in (
        "説明変数があるのは46件",
        "時点によって値が変わる説明変数を使える42件",
        "Chronos-2やGBDTはありません",
        "出力を元の単位に戻す計算を変えました",
        "0.831から0.948に悪化しました",
        "30課題でスキルスコアが36.7%から43.0%へ6.3ポイント",
        "これは予測誤差が54.6%減ったという意味ではありません",
        "共有在庫1グループ・1期間当たりの平均費用",
        "シミュレーションでの結果は93.07%でした",
        "Favoritaではすべて直近履歴を使うLightGBMを下回り",
        "論文の表に方式間の差の信頼区間は載っていません",
    ):
        assert claim in section.decode()

LATENT_START = FORECAST_END
LATENT_END = b'<a id="thread-causal-placement-and-assortment"></a>'


def split_latent(data):
    prefix, body = data.split(LATENT_START)
    section, suffix = body.split(LATENT_END)
    return prefix, section, suffix


def before_latent_review(new):
    previous = subprocess.check_output(
        ["git", "cat-file", "blob", "f6815680eec3b9bbec3d73713eb7aa634a31be9f"], cwd=ROOT
    )
    assert hashlib.sha256(previous).hexdigest() == (
        "9a5d3cffe88babad96a98738e5349fdd85d0bfb814f6318713b740d6bfff144b"
    )
    prefix, section, suffix = split_latent(new)
    old_prefix, old_section, old_suffix = split_latent(previous)
    assert prefix == old_prefix
    assert suffix == old_suffix
    assert section != old_section
    assert hashlib.sha256(section).hexdigest() == (
        "7f7b2e7fc0e827e5c2c0aba79e99c85a61c4778604f2145f58d82f08186165db"
    )
    return prefix + LATENT_START + old_section + LATENT_END + suffix


def test_latent_demand_review_separates_forecast_and_observed_sales_proxy():
    new = READABLE.read_bytes()
    previous = before_latent_review(before_placement_review(before_modularity_review(before_harness_review(new))))
    _, section, _ = split_latent(new)
    _, old_section, _ = split_latent(previous)
    identifiers = rb"(?<![0-9])\d{4}\.\d{5}(?![0-9])"
    assert set(re.findall(identifiers, section)) == set(re.findall(identifiers, old_section))
    for claim in (
        "WAPEは29.02%に2.73ポイント下がり、WPEは+2.58%",
        "iTransformerで補うと、WAPEは29.26%、WPEは+0.57%",
        "実際の欠品日に買えなかった数量を測ったわけではありません",
        "学習に使わなかった販売シーズンを時系列順に再生し",
        "地点Cでは2%から3%に上がりました",
        "欠品で需要の一部が記録に残りませんでした",
        "充足率は82.3%から95.6%に上がりました",
        "利益の試算は0.3395から0.2413に下がりました",
        "固定の発注ルールと比べた値です",
        "充足率の分母に本来の需要ではなく観測売上を使いました",
    ):
        assert claim in section.decode()

def public_suffix_before_review(new, start):
    """Recover the exact earlier candidate without private unstaged Git objects."""
    public = subprocess.check_output(
        ["git", "cat-file", "blob", "f6815680eec3b9bbec3d73713eb7aa634a31be9f"], cwd=ROOT
    )
    assert hashlib.sha256(public).hexdigest() == (
        "9a5d3cffe88babad96a98738e5349fdd85d0bfb814f6318713b740d6bfff144b"
    )
    reviewed_prefix, _ = new.split(start)
    _, published_suffix = public.split(start)
    return reviewed_prefix + start + published_suffix


PLACEMENT_START = LATENT_END
PLACEMENT_END = b'<a id="thread-ml-pipeline-modularity"></a>'


def split_placement(data):
    prefix, body = data.split(PLACEMENT_START)
    section, suffix = body.split(PLACEMENT_END)
    return prefix, section, suffix


def before_placement_review(new):
    previous = public_suffix_before_review(new, PLACEMENT_START)
    assert hashlib.sha256(previous).hexdigest() == (
        "8370b983c47c2fbb2adf998fe9fcbd13a3551ee166c2692aaa86fb760ad8e593"
    )
    prefix, section, suffix = split_placement(new)
    old_prefix, old_section, old_suffix = split_placement(previous)
    assert prefix == old_prefix
    assert suffix == old_suffix
    assert section != old_section
    assert hashlib.sha256(section).hexdigest() == (
        "819f62a3d368ac94ec020ddfaf54ace4383ee726d3d44367a199105e6e2245c5"
    )
    return prefix + PLACEMENT_START + old_section + PLACEMENT_END + suffix


def test_placement_review_separates_models_historical_comparisons_and_field_trials():
    new = READABLE.read_bytes()
    before_placement_review(before_modularity_review(before_harness_review(new)))
    _, section, _ = split_placement(new)
    for claim in (
        "比べたのは購買の有無であり、面積を変えたかどうかではありません",
        "売上が11.83%増、粗利が9.50%増",
        "面積を変えたことだけで売上や粗利が増えたかは分かりません",
        "同じ効果推定値に判断ごとに別々の補正を加えます",
        "固定効果回帰で推定したカテゴリー売上の差は、変更中が+21.2%、元へ戻した後が+27.6%",
        "売上や顧客層などが似た店から選び、無作為には割り付けていません",
        "3か月後と6か月後の差の95%信頼区間はゼロを含みます",
    ):
        assert claim in section.decode()

MODULARITY_START = PLACEMENT_END
MODULARITY_END = b'<a id="thread-agent-architecture-and-harness"></a>'


def split_modularity(data):
    prefix, body = data.split(MODULARITY_START)
    section, suffix = body.split(MODULARITY_END)
    return prefix, section, suffix


def before_modularity_review(new):
    previous = public_suffix_before_review(new, MODULARITY_START)
    assert hashlib.sha256(previous).hexdigest() == (
        "0621580755dc1aa3eaa96afab303013dd655577ef455ce8c06f8d3ae8cd3461a"
    )
    prefix, section, suffix = split_modularity(new)
    old_prefix, old_section, old_suffix = split_modularity(previous)
    assert prefix == old_prefix
    assert suffix == old_suffix
    assert section != old_section
    assert hashlib.sha256(section).hexdigest() == (
        "dfa1ccb37ca85875075e99a84f4c7f4da9b3c14f4f4638cf323ba6ea58b64f46"
    )
    return prefix + MODULARITY_START + old_section + MODULARITY_END + suffix


def test_modularity_review_separates_rescoring_behavior_and_runtime_guarantees():
    new = READABLE.read_bytes()
    before_modularity_review(before_harness_review(new))
    _, section, _ = split_modularity(new)
    for claim in (
        "同じ627件の変更案を二通りで採点",
        "45.9%、応答までの検査だけを外すと69.4%",
        "クリックやセッション全体の指標まで同じ精度では予測できません",
        "推薦の表示が7%減り",
        "実験では処理を分けると配分がわずかに変わりました",
        "中央値は1/2.23",
        "どれからキャッシュを読み戻し、どの要求をまとめて処理するか",
    ):
        assert claim in section.decode()

HARNESS_START = MODULARITY_END


def before_harness_review(new):
    previous = public_suffix_before_review(new, HARNESS_START)
    assert hashlib.sha256(previous).hexdigest() == (
        "3f662a76ac6d35f573c092cab08921b2fce7a2d0a24f24a67729f183f7c55054"
    )
    prefix, section = new.split(HARNESS_START)
    old_prefix, old_section = previous.split(HARNESS_START)
    assert prefix == old_prefix
    assert section != old_section
    assert hashlib.sha256(section).hexdigest() == (
        "027f21a3685220cab32ca0c9d803c37963e57e449b4bccc03b1ce28793225d87"
    )
    return prefix + HARNESS_START + old_section


def test_harness_review_preserves_benchmark_conditions_and_revision_scope():
    new = READABLE.read_bytes()
    before_harness_review(new)
    _, section = new.split(HARNESS_START)
    for claim in (
        "最初のトークンを返すまでの平均は1.5秒",
        "方式全体でクリック率（CTR）が相対で3.17%上がり",
        "初回合格率がほぼ同じで",
        "行動ごとに選んだ課題で何割にその行動が現れたかの平均",
        "課題の失敗率でも、履歴を削ったことの因果効果でもありません",
        "差の90%区間全体が±5ポイント以内",
        "応答上限だけの影響は分かりません",
    ):
        assert claim in section.decode()
