"""Retain the original HASTERAD evidence receipt as the download's prose evolves."""
from hashlib import sha256
import json

HASTERAD_EVIDENCE = 'papers/hasterad-retail-substitution/evidence.md'


def receipt(root):
    row = json.loads((root / 'tests/hasterad_evidence_revision.json').read_text())
    assert row['path'] == HASTERAD_EVIDENCE
    return row


def hasterad_evidence_hash(root, path, expected, algorithm):
    if path != HASTERAD_EVIDENCE:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_hasterad_evidence(root, path, current):
    if path != HASTERAD_EVIDENCE:
        return current
    row = receipt(root)
    prior = row['original'].encode()
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    assert sha256(prior).hexdigest() == row['before']['sha256'], path
    return prior
