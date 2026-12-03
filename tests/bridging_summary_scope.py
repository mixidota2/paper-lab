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
    assert ids(raw) == row['after'], path
    old, new = (data[key] for key in ('before_overview', 'after_overview'))
    if path.endswith('.yaml'):
        old, new = ('\n'.join('    ' + line if line else '' for line in text.splitlines())
                    for text in (old, new))
    assert raw.count(new.encode()) == 1, path
    restored = raw.replace(new.encode(), old.encode(), 1)
    assert ids(restored) == row['before'], path
    return restored


def summary_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = records(root)['files'][path]
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
