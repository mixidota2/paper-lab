"""Recognize only the reviewed LinkedIn author summary and the download mirror."""
import json
from hashlib import sha1, sha256

PATHS = frozenset(f'papers/linkedin-prediction-to-incrementality/{name}' for name in ('README.md', 'lab.yaml'))


def identities(data):
    return {'blob': sha1(f'blob {len(data)}\0'.encode() + data).hexdigest(),
            'sha256': sha256(data).hexdigest()}


def _row(root, path):
    rows = json.loads((root / 'tests/linkedin_author_overview_receipt.json').read_text())
    assert rows.keys() == PATHS
    return rows[path]


def before_linkedin_author_overview(root, path, data):
    if path not in PATHS:
        return data
    row = _row(root, path)
    assert identities(data) == row['after'], path
    new = row['new'].encode()
    assert data.count(new) == 1, path
    prior = data.replace(new, row['old'].encode(), 1)
    assert identities(prior) == row['before'], path
    return prior


def linkedin_author_overview_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = _row(root, path)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
