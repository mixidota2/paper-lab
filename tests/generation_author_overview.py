"""Restore the earlier generation-retrieval guard without accepting unreviewed changes."""
import json
from hashlib import sha1, sha256

PATHS = frozenset(f'papers/case-against-generation-retrieval/{name}'
                  for name in ('README.md', 'lab.yaml'))


def _row(root, path):
    rows = json.loads((root / 'tests/generation_author_overview_receipt.json').read_text())
    assert rows.keys() == PATHS
    return rows[path]


def _ids(raw):
    return {'sha256': sha256(raw).hexdigest(),
            'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}


def before_generation_author_overview(root, path, raw):
    if path not in PATHS:
        return raw
    row = _row(root, path)
    assert _ids(raw) == row['after'], path
    for change in reversed(row['changes']):
        new = change['new'].encode()
        assert raw.count(new) == 1, path
        raw = raw.replace(new, change['old'].encode(), 1)
    assert _ids(raw) == row['before'], path
    return raw


def generation_author_overview_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = _row(root, path)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
