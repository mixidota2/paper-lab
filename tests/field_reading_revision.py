"""Prove that each new passage or method is the one reviewed against the paper."""
from hashlib import sha256
import json

PATHS = frozenset({'guides/shelf-decisions.md', 'guides/store-layout-fixed-counts.md',
                   'papers/ono-inventory-forecast-selection/method.md'})

def receipts(root):
    rows = json.loads((root/'tests/field_reading_receipt.json').read_text())
    assert rows.keys() == PATHS
    return rows

def field_reading_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = receipts(root)[path]
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]

def before_field_reading(root, path, current):
    if path not in PATHS:
        return current
    row = receipts(root)[path]
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    lines = current.decode().splitlines(keepends=True)
    end = len(lines)
    for start, stop, old in reversed(row['prior_spans']):
        assert 0 <= start <= stop <= end, path
        lines[start:stop] = [old]
        end = start
    prior = ''.join(lines).encode()
    assert sha256(prior).hexdigest() == row['before']['sha256'], path
    return prior
