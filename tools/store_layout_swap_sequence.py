"""Compare feasible two-position exchanges in the fixed-count synthetic store."""
from collections import deque
from itertools import combinations
import json

from store_layout_fixed_counts_example import (
    COL, FIXED_CURRENT, connected, layouts, optimum, scores,
)


def changed_positions(a, b):
    return tuple(i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y)


def graph(vertices):
    edges = {node: [] for node in vertices}
    for a, b in combinations(vertices, 2):
        if len(changed_positions(a, b)) == 2:
            edges[a].append(b)
            edges[b].append(a)
    return {node: tuple(sorted(neighbors)) for node, neighbors in edges.items()}


def shortest(edges, value, start, goal, floor=None):
    if floor is not None and value[start] < floor:
        return None
    previous = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = previous[node]
            return tuple(reversed(path))
        for neighbor in edges[node]:
            if neighbor not in previous and (floor is None or value[neighbor] >= floor):
                previous[neighbor] = node
                queue.append(neighbor)
    return None


def report_path(path, value):
    if path is None:
        return None
    rows = [{'layout': [''.join(node[i:i + COL]) for i in range(0, len(node), COL)],
             'score': value[node]} for node in path]
    for row, a, b in zip(rows[1:], path[:-1], path[1:], strict=True):
        row['changed_row_col'] = [[p // COL + 1, p % COL + 1] for p in changed_positions(a, b)]
    return {'swaps': len(path) - 1, 'steps': rows}


def run():
    feasible = sorted(u for u in layouts() if connected(u))
    edges = graph(feasible)
    value = {node: scores(node)[2] for node in feasible}
    start, goal = FIXED_CURRENT, optimum(feasible, 2)
    start_score = value[start]
    return {'synthetic': True, 'feasible_layouts': len(feasible),
            'undirected_swaps': sum(map(len, edges.values())) // 2,
            'first_swap_scores': sorted(value[node] for node in edges[start]),
            'paths': {'no_floor': report_path(shortest(edges, value, start, goal), value),
                      'one_point_below_start': report_path(
                          shortest(edges, value, start, goal, floor=start_score - 1), value),
                      'at_least_start': report_path(
                          shortest(edges, value, start, goal, floor=start_score), value)}}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
