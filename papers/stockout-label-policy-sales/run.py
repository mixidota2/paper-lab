"""Deterministic, invented sales example, not the paper's fitted models."""
import json
from fractions import Fraction as F
from pathlib import Path

# (forecast-time history group, target-day stockout flag, recorded sales)
TRAIN = [(g, flag, y) for g, a, b in
         [('平常', (7, 8, 9), (0, 0, 0)),
          ('欠品が続いた', (11, 12, 13), (0, 0, 0))]
         for flag, values in [(False, a), (True, b)] for y in values]
TEST = [('平常', False, 8), ('欠品が続いた', False, 12)] + [
    (g, True, 0) for g in ('平常', '欠品が続いた') for _ in range(3)]
TAILS = (F(1, 2), F(1, 5), F(1, 10))


def empirical_quantile(values, p):
    ordered = sorted(values)
    rank = p * len(ordered)
    index = -(-rank.numerator // rank.denominator) - 1
    return ordered[index]


def forecast(history_group, use_history, filter_training):
    # No target flag is passed to the forecast function.
    sales = [y for g, flag, y in TRAIN if (not use_history or g == history_group)
             and (not filter_training or not flag)]
    return (empirical_quantile(sales, F(1, 2)),
            [(empirical_quantile(sales, a / 2),
              empirical_quantile(sales, 1 - a / 2)) for a in TAILS])


def wis(y, median, intervals):
    total = F(abs(y - median), 2)
    for a, (lo, hi) in zip(TAILS, intervals, strict=True):
        total += a / 2 * (hi - lo) + max(lo - y, 0) + max(y - hi, 0)
    return total / F(7, 2)


def score(use_history, filter_training, scope):
    rows = [(g, flag, y) for g, flag, y in TEST if
            scope == 'all' or flag == (scope == 'flagged')]
    values, covers, widths = [], [], []
    for g, _, y in rows:
        median, intervals = forecast(g, use_history, filter_training)
        values.append(wis(y, median, intervals))
        lo, hi = intervals[1]
        covers.append(lo <= y <= hi)
        widths.append(hi - lo)
    n = len(rows)
    return dict(wis=str(sum(values) / n), count=n,
                covered=sum(covers), width=str(F(sum(widths), n)))


def results():
    frames = []
    scopes = [('unflagged', '欠品の記録がない日'), ('all', '全日'),
              ('flagged', '欠品の記録がある日')]
    for use_history in (False, True):
        history = '欠品履歴あり' if use_history else '欠品履歴なし'
        for scope, label in scopes:
            scores = [score(use_history, x, scope) for x in (False, True)]
            bars = [{'label': name, 'value': round(float(F(data['wis'])), 4)}
                    for name, data in zip(('全日で学習', '欠品の記録がない日だけで学習'), scores, strict=True)]
            a, b = scores
            frames.append({'value': len(frames) + 1, 'bars': bars, 'details': scores,
                           'note': f'{history}。採点したのは「{label}」に当たる{a["count"]}日です。'
                                   f'実際の販売個数が80%予測区間に入ったのは、全日で学んだ予測で{a["covered"]}日、'
                                   f'欠品の記録がない日だけで学んだ予測で{b["covered"]}日でした。'
                                   f'区間の平均幅は順に{a["width"]}個、{b["width"]}個です。'})
    assert len(frames) == 6
    assert F(frames[3]['details'][1]['wis']) < F(frames[3]['details'][0]['wis'])
    assert F(frames[4]['details'][1]['wis']) > F(frames[4]['details'][0]['wis'])
    assert F(frames[3]['details'][1]['wis']) < F(frames[0]['details'][1]['wis'])
    return {'explorer': {'label': '比較の組み合わせ（1〜3は履歴なし、4〜6は履歴あり）',
                         'unit': '', 'metric': '区間予測の誤差（WIS）', 'default': 3,
                         'frames': frames}}


if __name__ == '__main__':
    Path(__file__).with_name('results.json').write_text(
        json.dumps(results(), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
