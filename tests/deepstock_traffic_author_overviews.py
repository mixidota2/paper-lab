"""Recover the exact preceding edition of these four prose files."""
import json
from hashlib import sha1, sha256

SLUGS = ('deepstock-policy-regularized-inventory-drl', 'traffic-forecast-to-decision-value')
PATHS = frozenset(f'papers/{slug}/{name}' for slug in SLUGS for name in ('README.md', 'lab.yaml'))


def identities(raw):
    return {'sha256': sha256(raw).hexdigest(),
            'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}


def _record(root, path):
    contents = json.loads((root / 'tests/deepstock_traffic_author_overviews.json').read_text())
    assert contents.keys() == PATHS
    return contents[path]


def before_deepstock_traffic_author_overview(root, path, raw):
    if path not in PATHS:
        return raw
    row = _record(root, path)
    assert identities(raw) == row['after'], path
    new = row['new'].encode()
    assert raw.count(new) == 1, path
    prior = raw.replace(new, row['old'].encode(), 1)
    assert identities(prior) == row['before'], path
    return prior


def deepstock_traffic_author_overview_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = _record(root, path)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
