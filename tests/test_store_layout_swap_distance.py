"""Validate the added distance limit against exact reachability by a second algorithm."""
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

import pytest

from shelf_reader_followup import LAYOUT, before_shelf_distance, identities, shelf_reader_followup_hash

ROOT = Path(__file__).resolve().parents[1]


def test_exact_distances_and_reachable_configurations(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT/'tools'))
    from store_layout_fixed_counts_example import COL, FIXED_CURRENT, connected, layouts, scores
    actual = json.loads(subprocess.check_output([
        sys.executable, ROOT/'tools/store_layout_swap_distance.py']))
    assert actual['synthetic_only'] is True
    assert actual['metric'] == 'manhattan_distance_in_cells'
    assert (actual['start'], actual['goal']) == (108, 124)
    vertices = sorted(x for x in layouts() if connected(x))
    assert actual['layouts_meeting_shelf_constraints'] == len(vertices) == 16
    score = {x: scores(x)[2] for x in vertices}
    goal = max(vertices,key=score.get)
    assert sum(score[x] == 124 for x in vertices) == 1
    for row, cap, undirected, steps in zip(actual['rows'], (1,2,3,4), (8,20,28,32),
                                          ((None,None),(7,None),(4,None),(4,5)), strict=True):
        assert row['grid_distance_cap'] == cap
        assert row['undirected_swaps'] == undirected
        for key, floor, expected in zip(('no_floor','floor_107'), (None,107), steps, strict=True):
            a = row['outcomes'][key]
            assert a['floor'] == floor
            kept = [x for x in vertices if floor is None or score[x]>=floor]
            n = len(kept)
            distance = [[0 if i == j else n for j in range(n)] for i in range(n)]
            for i,j in combinations(range(n),2):
                x,y = kept[i],kept[j]
                d = [p for p in range(len(x)) if x[p] != y[p]]
                if len(d) == 2:
                    r,c = divmod(d[0], COL)
                    s,t = divmod(d[1], COL)
                    if abs(r-s)+abs(c-t) <= cap:
                        distance[i][j] = distance[j][i] = 1
            # Floyd–Warshall, not the breadth-first search used by production code.
            for k in range(n):
                for i in range(n):
                    for j in range(n):
                        distance[i][j] = min(distance[i][j], distance[i][k] + distance[k][j])
            from_start = distance[kept.index(FIXED_CURRENT)]
            reachable = [x for x,d in zip(kept,from_start,strict=True) if d<n]
            assert a['reachable'] == len(reachable)
            assert a['best_reachable'] == max(map(score.__getitem__, reachable))
            if expected is None:
                assert from_start[kept.index(goal)] == n
                assert a['path_to_goal'] is None
            else:
                p = a['path_to_goal']
                assert p['swaps'] == from_start[kept.index(goal)] == expected
                route = [tuple(''.join(st['layout'])) for st in p['steps']]
                assert route[0]==FIXED_CURRENT and route[-1]==goal
                for node, step in zip(route,p['steps'],strict=True):
                    assert node in reachable and step['score']==score[node]
                for x,y in zip(route,route[1:]):
                    assert distance[kept.index(x)][kept.index(y)] == 1


def test_distance_guide_keeps_every_earlier_byte_and_has_calc_results():
    latest=(ROOT/LAYOUT).read_bytes()
    prior=before_shelf_distance(ROOT, latest)
    assert '| 4マス | 4回 | 5回 |'.encode() in latest
    assert '距離3マスまでなら4回'.encode() in latest
    assert '近い棚だけを交換'.encode() not in prior
    summ = json.loads((ROOT/'tests/shelf_reader_followup_receipt.json').read_text())['files'][LAYOUT]
    assert identities(latest)['sha256'] == shelf_reader_followup_hash(ROOT,LAYOUT,summ['before']['sha256'],'sha256')
    with pytest.raises(AssertionError):
        before_shelf_distance(ROOT,latest+b'\n')
