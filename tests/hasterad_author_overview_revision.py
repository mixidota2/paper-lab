"""Preserve the exact previously checked HASTERAD overview when checking historical artifacts."""
from hashlib import sha256
import json

HASTERAD_PATH = 'papers/hasterad-retail-substitution/lab.yaml'


def receipt(root):
    row = json.loads((root / 'tests/hasterad_author_overview_revision.json').read_text())
    assert row['path'] == HASTERAD_PATH
    return row


def hasterad_author_overview_hash(root, path, expected, algorithm='sha256'):
    if path != HASTERAD_PATH:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_hasterad_author_overview(root, path, current):
    if path != HASTERAD_PATH:
        return current
    row = receipt(root)
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    new, old = row['new'].encode(), row['old'].encode()
    assert current.count(new) == 1, path
    prior = current.replace(new, old, 1)
    assert sha256(prior).hexdigest() == row['before']['sha256'], path
    return prior
