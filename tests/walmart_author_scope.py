"""Allow exact author overview and denominator changes, not arbitrary edits."""
from hashlib import sha256, sha1
import json

PATHS = {'papers/walmart-demand-transfer/lab.yaml', 'papers/walmart-demand-transfer/method.md'}


def row(root, path):
    rows = json.loads((root / 'tests/walmart_author_scope.json').read_text())
    assert set(rows) == PATHS
    return rows[path]


def ids(raw):
    return {'sha256': sha256(raw).hexdigest(),
            'blob': sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()}


def before_walmart_author(root, path, raw):
    if path not in PATHS:
        return raw
    record = row(root, path)
    if later := record.get('later'):
        assert later['before'] == record['after'], path
        assert ids(raw) == later['after'], path
        current = later['new'].encode()
        assert raw.count(current) == 1, path
        raw = raw.replace(current, later['old'].encode(), 1)
    assert ids(raw) == record['after'], path
    old = record['old'].encode()
    assert ids(old) == record['before'], path
    return old


def walmart_author_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    record = row(root, path)
    assert expected == record['before'][algorithm], path
    return record.get('later', record)['after'][algorithm]
