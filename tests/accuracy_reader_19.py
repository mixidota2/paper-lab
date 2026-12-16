"""Preserve the pre-rewrite Accuracy Is Not Service edition and pin the new one."""
import hashlib
import json
from pathlib import Path

PAPER = 'papers/accuracy-not-service-intermittent-demand'
FILES = ('README.md', 'lab.yaml', 'mapping.md', 'method.md')
PATHS = frozenset(f'{PAPER}/{filename}' for filename in FILES)


def _row(root, path):
    rows = json.loads((root / 'tests/accuracy_reader_19.json').read_text())
    assert rows.keys() == PATHS
    return rows[path]


def ids(raw):
    return {'sha256': hashlib.sha256(raw).hexdigest(),
            'blob': hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}


def before_accuracy_reader_19(root, path, raw):
    if path not in PATHS:
        return raw
    row = _row(root, path)
    assert ids(raw) == row['after'], path
    archive = (root / 'tests/accuracy_reader_archive' / Path(path).name).read_bytes()
    assert ids(archive) == row['before'], path
    return archive


def accuracy_reader_19_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = _row(root, path)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
