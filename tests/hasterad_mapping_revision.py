"""Retain the original HASTERAD mapping receipt as the download's prose evolves."""
from hashlib import sha256
import json

HASTERAD_MAPPING = 'papers/hasterad-retail-substitution/mapping.md'


def receipt(root):
    row = json.loads((root / 'tests/hasterad_mapping_revision.json').read_text())
    assert row['path'] == HASTERAD_MAPPING
    return row


def hasterad_mapping_hash(root, path, expected, algorithm):
    if path != HASTERAD_MAPPING:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_hasterad_mapping(root, path, current):
    if path != HASTERAD_MAPPING:
        return current
    row = receipt(root)
    prior = row['original'].encode()
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    assert sha256(prior).hexdigest() == row['before']['sha256'], path
    return prior
