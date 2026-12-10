"""Exact reviewed wording of the paper's sales unit and the toy's counted items."""
import json
from hashlib import sha1, sha256

PREFIX = 'papers/stockout-label-policy-sales/'
PATHS = frozenset(PREFIX + f for f in ('lab.yaml', 'README.md', 'method.md', 'mapping.md', 'run.py', 'results.json'))


def _ids(raw):
    return {'sha256': sha256(raw).hexdigest(),
            'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}


def _row(root, path):
    rows = json.loads((root / 'tests/stockout_sales_units_receipt.json').read_text())
    assert rows.keys() == PATHS
    return rows[path]


def before_stockout_sales_units(root, path, raw):
    if path not in PATHS:
        return raw
    row = _row(root, path)
    assert _ids(raw) == row['after'], path
    previous=raw.decode().splitlines(keepends=True)
    for lo, hi, old in reversed(row['previous_spans']):
        previous[lo:hi] = [old]
    raw=''.join(previous).encode()
    assert _ids(raw) == row['before'], path
    return raw


def stockout_sales_units_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = _row(root, path)
    assert row['before'][algorithm] == expected, path
    return row['after'][algorithm]
