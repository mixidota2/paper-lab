"""Reverse only the exact reviewed Common Threshold article body."""
from hashlib import sha256
import json

PATH = 'papers/inventory-common-threshold-history/lab.yaml'


def receipt(root):
    row = json.loads((root / 'tests/common_threshold_author_scope.json').read_text())
    assert row['path'] == PATH
    return row


def common_threshold_author_hash(root, path, expected, algorithm):
    if path != PATH:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_common_threshold_author(root, path, current):
    if path != PATH:
        return current
    row = receipt(root)
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    new, old = row['new'].encode(), row['old'].encode()
    assert current.count(new) == 1, path
    prior = current.replace(new, old, 1)
    assert sha256(prior).hexdigest() == row['before']['sha256'], path
    return prior
