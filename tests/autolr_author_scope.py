"""Validate the exact AutoLR prose transition independently of older receipts."""
from hashlib import sha1, sha256
import json

SLUG = 'autolr-dashen'
PATHS = frozenset(f'papers/{SLUG}/{name}' for name in ('lab.yaml','method.md','mapping.md'))


def ids(raw):
    return dict(sha256=sha256(raw).hexdigest(),
                blob=sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest())


def row(root, path):
    rows = json.loads((root/'tests/autolr_author_scope.json').read_text())
    assert set(rows) == PATHS
    return rows[path]


def before_article(root, path, raw):
    if path not in PATHS:
        return raw
    record = row(root,path)
    later = record.get('later')
    if later is not None:
        assert later['before'] == record['after'], path
        assert ids(raw) == later['after'], path
        new = later['new'].encode()
        assert raw.count(new) == 1, path
        raw = raw.replace(new, later['old'].encode(), 1)
    assert ids(raw) == record['after'], path
    old = record['original'].encode()
    assert ids(old) == record['before'], path
    return old


def article_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    record = row(root,path)
    assert expected == record['before'][algorithm], path
    later = record.get('later')
    if later is None:
        return record['after'][algorithm]
    assert later['before'] == record['after'], path
    return later['after'][algorithm]
