"""The toy evaluates recorded sales, not unobserved demand or paper performance."""
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json

from paper_lab.models import load_lab

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / 'papers' / 'stockout-label-policy-sales'
spec = spec_from_file_location('stockout_label_toy', PAPER / 'run.py')
toy = module_from_spec(spec)
spec.loader.exec_module(toy)


def test_training_policy_and_scoring_scope_are_independent():
    without = toy.score(True, False, 'unflagged')
    filtered = toy.score(True, True, 'unflagged')
    assert (F(without['wis']), F(filtered['wis'])) == (F(183, 70), F(8, 35))
    without = toy.score(True, False, 'all')
    filtered = toy.score(True, True, 'all')
    assert (F(without['wis']), F(filtered['wis'])) == (F(54, 35), F(248, 35))
    assert (without['count'], without['covered'], filtered['covered']) == (8, 8, 2)
    assert (without['width'], filtered['width']) == ('11', '2')


def test_forecast_time_and_interval_score():
    assert toy.forecast('平常', True, True) == (8, [(7, 9), (7, 9), (7, 9)])
    assert toy.forecast('欠品が続いた', True, True) == (12, [(11, 13), (11, 13), (11, 13)])
    assert toy.wis(8, 8, [(7, 9)] * 3) == F(8, 35)
    assert toy.wis(0, 8, [(7, 9)] * 3) == F(258, 35)


def test_schema_results_and_pdf_reference_agree():
    lab = load_lab(PAPER)
    assert lab.doi == '10.1038/s41598-026-81756-8'
    assert lab.urls.pdf.endswith('_reference.pdf')
    assert toy.results() == json.loads((PAPER / 'results.json').read_text())
    article = (PAPER / 'lab.yaml').read_text()
    for value in ('2,385系列', '0.6838', '0.6676', '0.6778', '0.6792', '0.7010',
                  '0.7107', '0.6499', '0.6705', '66.9%', '68.63%', '36件'):
        assert value in article


def test_paper_overview_and_lab_mapping_distinguish_scoring_from_model_selection():
    overview = load_lab(PAPER).sections['overview']
    assert '全日に合わせてモデルを選び直したものではありません' in overview
    assert '0.7010から0.7107' in overview
    assert 'Lab' not in overview and '人工例' not in overview
    mapping = (PAPER / 'mapping.md').read_text()
    assert '全日の販売値をよく予測するように設定を選び直した比較ではありません' in mapping
    assert '全日で学んだ予測の区間に入った実績は8日分' in mapping
    assert '欠品の記録がない日だけで学んだ予測では2日分' in mapping
    assert '欠品で買えなかった分の需要は予測していません' in mapping


def test_method_uses_absolute_weekly_difference_with_flagged_days_in_the_scale(tmp_path):
    from paper_lab.build import build
    from paper_result_overviews import before_paper_result_overview

    path = 'papers/stockout-label-policy-sales/method.md'
    raw = (ROOT/path).read_bytes()
    prior = before_paper_result_overview(ROOT, path, raw)
    assert '7日差の平均' in prior.decode()
    text = raw.decode()
    assert all(x in text for x in (
        '学習期間の販売値を7日ずらして', '日ごとの差の絶対値を平均し',
        '欠品が記録された日を含む組も入れました',
        '欠品の記録がある日を学習から外した場合も、同じ分母で採点しました',
        '分母で割る前のWIS',
    ))
    assert 'その他の設定は選び直していません' in text
    build(ROOT, site_dir=tmp_path)
    article = (tmp_path/'papers/stockout-label-policy-sales.html').read_text()
    assert '日ごとの差の絶対値を平均し' in article
    assert (tmp_path/'downloads/stockout-label-policy-sales/method.md').read_bytes() == raw
