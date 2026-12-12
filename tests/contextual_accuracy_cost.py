"""Restore the exact overview that preceded the inventory/accuracy clarification."""
from hashlib import sha1, sha256
import json

PAPER = 'papers/contextual-deconvolution/lab.yaml'


def ids(raw):
    return {
        'sha256': sha256(raw).hexdigest(),
        'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest(),
    }


def receipt(root):
    rows = json.loads((root / 'tests/contextual_accuracy_cost.json').read_text())
    assert rows.keys() == {PAPER}
    return rows[PAPER]


def before_contextual_accuracy_cost(root, path, raw):
    if path != PAPER:
        return raw
    row = receipt(root)
    assert ids(raw) == row['after'], path
    new = row['new'].encode()
    assert raw.count(new) == 1, path
    restored = raw.replace(new, row['old'].encode(), 1)
    assert ids(restored) == row['before'], path
    return restored


def contextual_accuracy_cost_hash(root, path, expected, algorithm):
    if path != PAPER:
        return expected
    row = receipt(root)
    assert row['before'][algorithm] == expected, path
    return row['after'][algorithm]
