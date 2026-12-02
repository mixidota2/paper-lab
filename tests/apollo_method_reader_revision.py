"""Verify exactly the ApolloPFN method document's latest before/after bytes."""
from hashlib import sha1, sha256
import json

METHOD = 'papers/apollopfn/method.md'


def _row(root):
    rows = json.loads((root / 'tests/apollo_method_reader_revision.json').read_text())
    assert set(rows) == {METHOD}
    return rows[METHOD]


def _digest(raw):
    return dict(sha256=sha256(raw).hexdigest(),
                blob=sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest())


def apollo_method_hash(root, path, expected, algorithm='sha256'):
    if path != METHOD:
        return expected
    row = _row(root)
    assert row['before'][algorithm] == expected, path
    return row['after'][algorithm]


def before_apollo_method(root, path, current):
    if path != METHOD:
        return current
    row = _row(root)
    assert _digest(current) == row['after'], path
    previous = row['before_text'].encode()
    assert _digest(previous) == row['before'], path
    return previous
