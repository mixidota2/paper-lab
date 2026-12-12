"""Preserve the original exact receipts after adding the revised paper's results."""
from hashlib import sha1, sha256
import json

BASE = 'papers/retail-forecast-decision-grain/'
PATHS = {BASE + suffix for suffix in ('lab.yaml', 'README.md', 'evidence.md')}


def ids(raw):
    return {
        'sha256': sha256(raw).hexdigest(),
        'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest(),
    }


def receipt(root, path):
    rows = json.loads((root / 'tests/retail_grain_v3_decisions.json').read_text())
    assert rows.keys() == PATHS
    return rows[path]


def before_retail_grain_v3(root, path, raw):
    if path not in PATHS:
        return raw
    row = receipt(root, path)
    assert ids(raw) == row['after'], path
    lines = raw.decode().splitlines(keepends=True)
    for start, stop, prior in reversed(row['edits']):
        lines[start:stop] = [prior]
    restored = ''.join(lines).encode()
    assert ids(restored) == row['before'], path
    return restored


def retail_grain_v3_hash(root, path, expected, algorithm):
    if path not in PATHS:
        return expected
    row = receipt(root, path)
    assert row['before'][algorithm] == expected, path
    return row['after'][algorithm]
