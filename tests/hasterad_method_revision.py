"""Retain the original HASTERAD method receipt as the download's prose evolves."""
from hashlib import sha256
import json

HASTERAD_METHOD = 'papers/hasterad-retail-substitution/method.md'


def receipt(root):
    row = json.loads((root / 'tests/hasterad_method_revision.json').read_text())
    assert row['path'] == HASTERAD_METHOD
    return row


def hasterad_method_hash(root, path, expected, algorithm):
    if path != HASTERAD_METHOD:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_hasterad_method(root, path, current):
    if path != HASTERAD_METHOD:
        return current
    row = receipt(root)
    prior = row['original'].encode()
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    assert sha256(prior).hexdigest() == row['before']['sha256'], path
    return prior
