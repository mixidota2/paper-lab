"""Small-rational arithmetic cross-check for arXiv:2610.34547v2 Eq. (8).

Expanding the Poisson tails by inclusion-exclusion is for exact small inputs,
not a numerically stable or scalable substitute for the authors' algorithm.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import factorial as fact
from pathlib import Path
import json


def by_arrivals(initial, theta, arrivals):
    work = Counter({(0,) * len(initial): Q(1)})
    for _ in range(arrivals):
        nxt = Counter()
        for sold, mass in work.items():
            available = [i for i, q in enumerate(initial) if sold[i] < q]
            total = 1 + sum(theta[i] for i in available)
            nxt[sold] += mass / total
            for i in available:
                successor = sold[:i] + (sold[i] + 1,) + sold[i+1:]
                nxt[successor] += mass * theta[i] / total
        work = nxt
    return work


def eq8(initial, theta, arrivals, sold):
    m = arrivals - sum(sold)
    if m < 0 or any(x < 0 or x > y for x, y in zip(sold, initial, strict=True)):
        return Q(0)
    remaining = [i for i, (x,y) in enumerate(zip(sold, initial, strict=True)) if x < y]
    exhausted = set(range(len(initial))).difference(remaining)
    a = 1 + sum(theta[i] for i in remaining)
    power = m + sum(sold[i] for i in remaining)
    coeff = a / Q(fact(m))
    for i in remaining:
        coeff *= theta[i]**sold[i] / fact(sold[i])
    total = Q(0)
    for n in range(len(exhausted)+1):
        for subset in combinations(sorted(exhausted), n):
            rate = a + sum(theta[i] for i in subset)
            for k in product(*(range(initial[i]) for i in subset)):
                weight = Q((-1)**n)
                for i, l in zip(subset, k, strict=True):
                    weight *= theta[i]**l / fact(l)
                exp = power + sum(k)
                total += weight * fact(exp) / Q(rate)**(exp+1)
    return coeff * total


def check():
    vectors = [
        (Q(1,2),Q(1)),(Q(2),Q(1,3)),
        (Q(1,4),Q(1),Q(3,2)),(Q(3),Q(3,5),Q(1,3)),
    ]
    scenarios = terminal_states = 0
    for theta in vectors:
        for initial in product(range(4), repeat=len(theta)):
            for arrivals in range(7):
                expected = by_arrivals(initial, theta, arrivals)
                assert sum(expected.values()) == 1
                for sales in product(*(range(y+1) for y in initial)):
                    actual = eq8(initial, theta, arrivals, sales)
                    assert actual == expected[sales], (theta, initial, arrivals, sales, actual)
                    terminal_states += 1
                scenarios += 1
    # One unit of each item, weights 1:1:1 before any sale.
    assert eq8((1,1),(Q(1),Q(1)),2,(1,1)) == Q(1,3)
    # Holding the assortment fixed instead gives 2 * (1/3) * (1/3).
    assert Q(2,9) != Q(1,3)
    return scenarios, terminal_states


def results():
    scenarios, terminal_states = check()
    frames = []
    for arrivals in range(1, 7):
        capped = eq8((1, 1), (Q(1), Q(1)), arrivals, (1, 1))
        fixed = Q(arrivals * (arrivals - 1), 3**arrivals)
        frames.append({
            'value': arrivals,
            'exact': [str(capped), str(fixed)],
            'bars': [
                {'label': '売り切れた商品を外す', 'value': round(float(100*capped), 4)},
                {'label': '品ぞろえを固定する', 'value': round(float(100*fixed), 4)},
            ],
            'note': f'来客は{arrivals}人です。AとBが各1点売れる確率は、'
                    f'売り切れを反映すると{capped}、品ぞろえを固定すると{fixed}です。',
        })
    assert frames[1]['exact'] == ['1/3','2/9']
    return {'validation': {'scenarios': scenarios, 'terminal_states': terminal_states},
            'explorer': {'label': '来客数', 'unit': '人', 'metric': 'AとBが各1点売れる確率（%）',
                         'default': 1, 'frames': frames}}


if __name__ == '__main__':
    Path(__file__).with_name('results.json').write_text(
        json.dumps(results(), ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )
