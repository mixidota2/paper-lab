"""Preserve the prior full rewrite while allowing this exact overview change."""
from hashlib import sha1, sha256
import json

SLUG = 'bridging-forecast-accuracy-inventory-kpis'
PATHS = {f'papers/{SLUG}/README.md', f'papers/{SLUG}/lab.yaml'}


def records(root):
    data = json.loads((root / 'tests/bridging_summary_scope.json').read_text())
    assert set(data['files']) == PATHS
    return data


def ids(raw):
    return {'sha256': sha256(raw).hexdigest(),
            'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}


def before_summary(root, path, raw):
    if path not in PATHS:
        return raw
    data = records(root)
    row = data['files'][path]
    for old_key, new_key, before_key, after_key in (
        ('after_overview', 'followup_overview', 'after', 'followup'),
        ('before_overview', 'after_overview', 'before', 'after'),
    ):
        assert ids(raw) == row[after_key], path
        old, new = (data[k] for k in (old_key, new_key))
        if path.endswith('.yaml'):
            old, new = ('\n'.join('    ' + line if line else '' for line in text.splitlines())
                        for text in (old, new))
        assert raw.count(new.encode()) == 1, path
        raw = raw.replace(new.encode(), old.encode(), 1)
        assert ids(raw) == row[before_key], path
    return raw


def summary_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = records(root)['files'][path]
    assert expected == row['before'][algorithm], path
    return row['followup'][algorithm]
