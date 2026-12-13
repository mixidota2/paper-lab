from paper_result_overviews import ids
import json

PATHS = frozenset(
    'papers/proximal-residual-value-inventory-placement/' + name
    for name in ('README.md', 'lab.yaml', 'method.md', 'mapping.md')
)


def row_for(root, path):
    rows = json.loads((root / 'tests/proximal_cost_comparators.json').read_text())
    assert rows.keys() == PATHS
    return rows[path]


def before_proximal_cost_comparators(root, path, raw):
    if path not in PATHS:
        return raw
    row = row_for(root, path)
    assert ids(raw) == row['after'], path
    for old, new in reversed(row['spans']):
        assert raw.count(new.encode()) == 1, path
        raw = raw.replace(new.encode(), old.encode(), 1)
    assert ids(raw) == row['before'], path
    return raw


def proximal_cost_comparators_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = row_for(root, path)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
