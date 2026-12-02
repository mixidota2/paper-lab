"""Greedy connected expansion on the existing synthetic Lab example only."""
import json
if __package__:
    from . import store_layout_fixed_counts_example as example
else:
    import store_layout_fixed_counts_example as example

CELLS = {p for p in example.POS if p % example.COL < 3}
ADJ = {p: {q for p2,q in example.EDGES if p2 == p}
          | {q for q,p2 in example.EDGES if p2 == p} for p in CELLS}

def linked(points: set[int]):
    if not points:
        return False
    reached = {min(points)}
    while (n := reached | {n for p in reached for n in ADJ[p] & points}) != reached:
        reached = n
    return reached == points

def build(first='A', pair=False):
    lookup = example.VALUES
    if first not in ('A', 'B'):
        raise ValueError(first)
    last = 'B' if first == 'A' else 'A'
    selected = set()
    placements = []
    tested = 0
    for _ in range(example.COUNTS[first]):
        unassigned = CELLS - selected
        options = unassigned if not selected else unassigned & set().union(*(ADJ[p] for p in selected))
        evaluated = []
        for p in sorted(options):
            tested += 1
            if not linked(unassigned - {p}):
                continue
            # Each current residual cell is provisionally the other category.
            # Changing p changes pair count only on edges incident to p.
            pair_change = len(ADJ[p] - selected) - len(ADJ[p] & selected)
            delta = lookup[first][p] - lookup[last][p] + (example.AB_BONUS * pair_change if pair else 0)
            evaluated.append((-delta, p, pair_change))
        if not evaluated:
            raise RuntimeError('greedy got stuck')
        inv, p, pair_change = min(evaluated)
        placements.append({"cell_1_based": (p // example.COL + 1, p % example.COL + 1),
                           "increment": -inv, "provisional_pair_change": pair_change})
        selected.add(p)
    layout = tuple(first if p in selected else last if p in CELLS else 'C' for p in example.POS)
    return layout, placements, tested

def rows(layout):
    return [''.join(layout[i:i+example.COL]) for i in range(0,len(layout),example.COL)]

def outcome(x, best):
    valid = example.connected(x)
    pos, adj, total = example.scores(x)
    return {"rows":rows(x),"counts": example.valid_counts(x), "feasible":valid, "pos":pos, "adjacent":adj,
            "total":total, "gap_points": best-total if valid else None,
            "gap_percent_of_exact": round(100*(best-total)/best,2) if valid else None}

def exact():
    layouts = [x for x in example.layouts() if example.connected(x)]
    return example.optimum(layouts,2), len(layouts)

def run():
    winner, n = exact()
    best = example.scores(winner)[2]
    data = {'exact_feasible_count':n,'exact_full_objective':outcome(winner,best),'methods':{}}
    for first in ('A','B'):
        for pair in (False,True):
            x, steps, tested = build(first,pair)
            label = f'grow_{first}_' + ('pair' if pair else 'position')
            data['methods'][label] = {**outcome(x,best), 'steps':steps,'tested_moves':tested}
    for name,x in {'current':example.FIXED_CURRENT,'unconstrained_greedy':example.greedy(),
                   'swap_from_current':example.swap_search(example.FIXED_CURRENT)}.items():
        data['methods'][name]=outcome(x,best)
    return data

if __name__ == '__main__':
    print(json.dumps(run(),indent=2))
