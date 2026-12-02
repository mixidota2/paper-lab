"""Preserve exactly the historical identities for two ORPR downloads."""
from hashlib import sha1, sha256
import json

SLUG = 'orpr-or-guided-pretrain-reinforce-inventory'
DOWNLOAD_PATHS = frozenset(f'papers/{SLUG}/{name}' for name in ('method.md', 'mapping.md'))


def _row(root, path):
    rows = json.loads((root / 'tests/orpr_reader_download_revision.json').read_text())
    assert set(rows) == DOWNLOAD_PATHS
    return rows[path]


def _digest(raw):
    return dict(sha256=sha256(raw).hexdigest(),
                blob=sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest())


def orpr_download_hash(root, path, expected, algorithm='sha256'):
    if path not in DOWNLOAD_PATHS:
        return expected
    row = _row(root, path)
    assert row['before'][algorithm] == expected, path
    return row['after'][algorithm]


def before_orpr_download(root, path, current):
    if path not in DOWNLOAD_PATHS:
        return current
    row = _row(root, path)
    assert _digest(current) == row['after'], path
    previous = row['before_text'].encode()
    assert _digest(previous) == row['before'], path
    return previous
