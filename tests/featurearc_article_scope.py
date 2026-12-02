"""Keep exact old FeatureArc articles restorable alongside the current prose."""
from hashlib import sha1, sha256
import json

SLUG = 'featurearc-inherited-defects-chain-gates'
PATHS = frozenset(f'papers/{SLUG}/{n}' for n in ('lab.yaml', 'README.md'))


def ids(raw):
    return dict(sha256=sha256(raw).hexdigest(),
                blob=sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest())


def row(root, path):
    rows = json.loads((root / 'tests/featurearc_article_scope.json').read_text())
    assert set(rows) == PATHS
    return rows[path]


def before_article(root, path, raw):
    if path not in PATHS:
        return raw
    r = row(root, path)
    assert ids(raw) == r['after'], path
    old = r['original'].encode()
    assert ids(old) == r['before'], path
    return old


def article_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    r = row(root, path)
    assert expected == r['before'][algorithm], path
    return r['after'][algorithm]
