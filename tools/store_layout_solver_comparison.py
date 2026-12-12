"""Run the same synthetic fixed-shelf-count example with SciPy 1.17.0."""
from itertools import combinations
import json

try:
    from . import store_layout_fixed_counts_example as ex
except ImportError:  # Direct script invocation.
    import store_layout_fixed_counts_example as ex

CATS = tuple(ex.COUNTS)
PAIRS = tuple((p, q) for a, b in ex.EDGES for p, q in ((a, b), (b, a)))


def connected_blocks():
    adj = {p: set() for p in ex.POS}
    for p, q in ex.EDGES:
        adj[p].add(q)
        adj[q].add(p)
    blocks = []
    for cat, count in ex.COUNTS.items():
        for positions in combinations(ex.POS, count):
            allowed = set(positions)
            seen = {positions[0]}
            pending = [positions[0]]
            while pending:
                new = (adj[pending.pop()] & allowed) - seen
                seen |= new
                pending.extend(new)
            if seen == allowed:
                blocks.append((cat, positions))
    return blocks


def assignment_scores():
    units = [cat for cat in CATS for _ in range(ex.COUNTS[cat])]
    return units, [ex.VALUES[cat] for cat in units]


def block_problem(pair_bonus):
    """A binary select/no-select variable per connected block and oriented edge."""
    blocks = connected_blocks()
    pairs = PAIRS if pair_bonus else ()
    n = len(blocks) + len(pairs)
    profit = [sum(ex.VALUES[cat][p] for p in slots) for cat, slots in blocks]
    profit.extend([pair_bonus] * len(pairs))
    rows = []

    def indicator(pred):
        return [int(pred(cat, slots)) for cat, slots in blocks] + [0] * len(pairs)

    # Select one block per category, and cover each shelf position exactly once.
    for cat in CATS:
        rows.append((indicator(lambda c, _: c == cat), 1, 1))
    for p in ex.POS:
        rows.append((indicator(lambda _, slots: p in slots), 1, 1))

    # z = x[A,p] * x[B,q]. Each x is the sum of eligible block selections.
    for j, (p, q) in enumerate(pairs, len(blocks)):
        a = indicator(lambda c, slots: c == 'A' and p in slots)
        b = indicator(lambda c, slots: c == 'B' and q in slots)
        za, zb = [[-x for x in row] for row in (a, b)]
        zab = [x + y for x, y in zip(a, b, strict=True)]
        za[j] = zb[j] = 1
        zab[j] = -1
        rows.extend([(za, -float('inf'), 0), (zb, -float('inf'), 0),
                     (zab, -float('inf'), 1)])
    assert len(profit) == n
    return blocks, profit, rows


def describe(layout, optimized):
    p, bonus, total = ex.scores(layout)
    assert ex.valid_counts(layout)
    return {
        'rows': [''.join(layout[i:i + ex.COL]) for i in range(0, len(layout), ex.COL)],
        'connected': ex.connected(layout), 'position': p, 'pair': bonus,
        'total': total, 'optimized': optimized,
    }


def solve():
    import numpy as np
    import scipy
    from scipy.optimize import Bounds, LinearConstraint, linear_sum_assignment, milp

    units, matrix = assignment_scores()
    row_indices, col_indices = linear_sum_assignment(matrix, maximize=True)
    layout = [''] * len(ex.POS)
    for row, column in zip(row_indices, col_indices, strict=True):
        layout[column] = units[row]
    output = {'scipy': scipy.__version__, 'assignment': describe(layout, ex.scores(layout)[0])}
    for mode, bonus in (('blocks_position', 0), ('blocks_pairs', ex.AB_BONUS)):
        blocks, profit, rows = block_problem(bonus)
        a, lower, upper = zip(*rows)
        n = len(profit)
        result = milp(-np.asarray(profit), integrality=np.ones(n), bounds=Bounds(0, 1),
                      constraints=LinearConstraint(a, lower, upper),
                      options={'time_limit': 30, 'mip_rel_gap': 0})
        if result.status != 0 or result.x is None or result.mip_gap != 0:
            raise RuntimeError(result.message)
        layout = [''] * len(ex.POS)
        for (cat, slots), chosen in zip(blocks, result.x[:len(blocks)], strict=True):
            if chosen > 0.5:
                for p in slots:
                    assert not layout[p]
                    layout[p] = cat
        assert ex.connected(layout)
        position, _, total = ex.scores(layout)
        optimized = total if bonus else position
        assert abs(result.fun + optimized) < 1e-8
        assert abs(result.mip_dual_bound + optimized) < 1e-8
        output[mode] = {
            **describe(layout, optimized), 'variables': n, 'constraints': len(rows),
            'upper_bound': round(-result.mip_dual_bound), 'relative_gap': result.mip_gap,
        }
    return output


if __name__ == '__main__':
    print(json.dumps(solve(), indent=2))
