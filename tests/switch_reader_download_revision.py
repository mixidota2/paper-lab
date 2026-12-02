"""Verify the three complete download rewrites and return their exact predecessors."""
from hashlib import sha1, sha256
import json

PATHS = frozenset(f'papers/switch-hurdle-intermittent-demand/{n}.md'
                  for n in ('README', 'method', 'mapping'))


def _row(root, path):
    records = json.loads((root / 'tests/switch_reader_download_revision.json').read_text())
    assert set(records) == PATHS
    return records[path]


def _digest(blob):
    return {'sha256': sha256(blob).hexdigest(),
            'blob': sha1(f'blob {len(blob)}\0'.encode() + blob).hexdigest()}


def switch_reader_download_hash(root, path, expected, algorithm='sha256'):
    if path not in PATHS:
        return expected
    row = _row(root, path)
    assert row['before'][algorithm] == expected
    return row['after'][algorithm]


def before_switch_reader_download(root, path, current):
    if path not in PATHS:
        return current
    row = _row(root, path)
    assert _digest(current) == row['after']
    before = row['before_text'].encode()
    assert _digest(before) == row['before']
    return before
