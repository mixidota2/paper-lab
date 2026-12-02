"""Test how a grid distance limit changes reachability in the existing synthetic store."""
import json

from store_layout_fixed_counts_example import COL, FIXED_CURRENT, connected, layouts, optimum, scores
from store_layout_swap_sequence import changed_positions, graph, report_path, shortest


def grid_distance(a, b):
    """The rows plus columns between the two exchanged cells, not travel distance."""
    i, j = changed_positions(a, b)
    ri, ci = divmod(i, COL)
    rj, cj = divmod(j, COL)
    return abs(ri - rj) + abs(ci - cj)


def run():
    vertices = sorted(x for x in layouts() if connected(x))
    all_edges = graph(vertices)
    weights = {x: scores(x)[2] for x in vertices}
    start, goal = FIXED_CURRENT, optimum(vertices, 2)
    rows = []
    for cap in (1, 2, 3, 4):
        edges = {x: tuple(y for y in adjacent if grid_distance(x, y) <= cap)
                 for x, adjacent in all_edges.items()}
        outcomes = {}
        for name, floor in [('no_floor', None), ('floor_107', 107)]:
            paths = {x: shortest(edges, weights, start, x, floor) for x in vertices}
            reachable = [x for x, p in paths.items() if p is not None]
            outcomes[name] = {
                'floor': floor, 'reachable': len(reachable),
                'best_reachable': max(weights[x] for x in reachable),
                'path_to_goal': report_path(paths[goal], weights),
            }
        rows.append({'grid_distance_cap': cap,
                     'undirected_swaps': sum(map(len, edges.values())) // 2,
                     'outcomes': outcomes})
    return {'synthetic_only': True, 'metric': 'manhattan_distance_in_cells',
            'layouts_meeting_shelf_constraints': len(vertices),
            'start': weights[start], 'goal': weights[goal], 'rows': rows}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
