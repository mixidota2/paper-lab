"""Retain the original HASTERAD readme receipt as the download's prose evolves."""
from hashlib import sha256
import json

HASTERAD_README = 'papers/hasterad-retail-substitution/README.md'


def receipt(root):
    row = json.loads((root / 'tests/hasterad_readme_revision.json').read_text())
    assert row['path'] == HASTERAD_README
    return row


def hasterad_readme_hash(root, path, expected, algorithm):
    if path != HASTERAD_README:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_hasterad_readme(root, path, current):
    if path != HASTERAD_README:
        return current
    row = receipt(root)
    prior = row['original'].encode()
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    assert sha256(prior).hexdigest() == row['before']['sha256'], path
    return prior
