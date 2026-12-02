"""Verify exact FeatureArc remaining-prose bytes without changing earlier receipts."""
import json
from featurearc_article_scope import SLUG, ids

PATHS = frozenset(f'papers/{SLUG}/{n}' for n in ('lab.yaml','README.md','method.md','mapping.md','evidence.md','experiment.md','render.py'))


def row(root, path):
    rows = json.loads((root / 'tests/featurearc_remaining_prose.json').read_text())
    assert set(rows) == PATHS
    return rows[path]


def before_remaining(root, path, raw):
    if path not in PATHS:
        return raw
    r = row(root, path)
    assert ids(raw) == r['after'], path
    lines = raw.decode().splitlines(keepends=True)
    for a, b, prior in reversed(r['prior_spans']):
        lines[a:b] = [prior]
    old = ''.join(lines).encode()
    assert ids(old) == r['before'], path
    return old


def remaining_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    r = row(root, path)
    assert expected == r['before'][algorithm], path
    return r['after'][algorithm]
