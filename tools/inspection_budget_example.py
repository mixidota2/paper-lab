"""Compare equal within-store rankings under one common two-inspection budget."""
import json


def within_store(scores):
    return sorted(range(len(scores)), key=lambda i: (-scores[i], i))


def pooled(scores, budget):
    return sorted(((store, i) for store in scores for i in range(len(scores[store]))),
                  key=lambda pair: (-scores[pair[0]][pair[1]], pair))[:budget]


def example():
    labels = {'A': [1, 0, 1, 0], 'B': [0, 0, 0, 0]}
    candidates = [{'A': [90, 60, 80, 50], 'B': [20, 19, 18, 17]},
                  {'A': [90, 60, 80, 50], 'B': [99, 98, 97, 96]}]
    eligible = [s for s, y in labels.items() if 0 < sum(y) < len(y)]
    results = []
    for scores in candidates:
        order = {s: within_store(x) for s, x in scores.items()}
        picked = pooled(scores, budget=2)
        hits = sum(labels[s][i] for s, i in picked)
        results.append({'store_order': {s: [i + 1 for i in indices] for s, indices in order.items()},
                        'within_mixed_windows_hits': {s: sum(labels[s][i] for i in order[s][:2]) for s in eligible},
                        'pooled_inspections': [[s, i + 1] for s, i in picked], 'hits': hits, 'misses': len(picked) - hits})
    return results


if __name__ == '__main__':
    print(json.dumps(example(), indent=2))
