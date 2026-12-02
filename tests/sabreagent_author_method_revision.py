"""Restore exact SabreAgent predecessors without changing older receipts."""
from hashlib import sha1, sha256
import json

SLUG = 'sabreagent-design-time-inventory'
PATHS = frozenset(f'papers/{SLUG}/{name}' for name in ('lab.yaml','README.md','method.md'))


def row(root, path):
    rows = json.loads((root / 'tests/sabreagent_author_method_revision.json').read_text())
    assert rows.keys() == PATHS
    return rows[path]


def identity(raw):
    return dict(sha256=sha256(raw).hexdigest(),
                blob=sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest())


def method_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    record = row(root, path)
    assert expected == record['before'][algorithm], path
    return record['after'][algorithm]


def before_method(root, path, current):
    if path not in PATHS:
        return current
    record = row(root, path)
    assert identity(current) == record['after'], path
    previous = record['original'].encode()
    assert identity(previous) == record['before'], path
    return previous
