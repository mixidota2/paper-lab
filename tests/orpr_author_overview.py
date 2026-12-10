"""Recognize only the reviewed ORPR author summary and the download mirror."""
import json
from hashlib import sha1, sha256

PATHS = frozenset(f'papers/orpr-or-guided-pretrain-reinforce-inventory/{name}' for name in ('README.md', 'lab.yaml'))


def identities(data):
    return {'blob': sha1(f'blob {len(data)}\0'.encode() + data).hexdigest(),
            'sha256': sha256(data).hexdigest()}


def _row(root, path):
    rows = json.loads((root / 'tests/orpr_author_overview_receipt.json').read_text())
    assert rows.keys() == PATHS
    return rows[path]


def before_orpr_author_overview(root, path, data):
    if path not in PATHS:
        return data
    row = _row(root, path)
    assert identities(data) == row['after'], path
    if (review := row.get('source_review')) is not None:
        assert identities(data) == review['after'], path
        stamp = review['new'].encode()
        assert data.count(stamp) == 1, path
        data = data.replace(stamp, review['old'].encode(), 1)
        assert identities(data) == review['before'], path
    if 'S2' in row:
        second = row['S2']['new'].encode()
        assert data.count(second) == 1, path
        data = data.replace(second, row['S2']['old'].encode(), 1)
    new = row['new'].encode()
    assert data.count(new) == 1, path
    prior = data.replace(new, row['old'].encode(), 1)
    assert identities(prior) == row['before'], path
    return prior


def orpr_author_overview_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = _row(root, path)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
