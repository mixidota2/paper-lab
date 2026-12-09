"""Bound the current Forecast Critic update without relaxing historic receipts."""
from hashlib import sha1, sha256
import json

PATHS = frozenset(('papers/forecast-critic/lab.yaml', 'papers/forecast-critic/README.md'))

def _identity(raw):
    blob = f'blob {len(raw)}\0'.encode() + raw
    return {'sha256': sha256(raw).hexdigest(), 'blob': sha1(blob).hexdigest()}

def _receipt(root, path):
    if path not in PATHS:
        return None
    return json.loads((root / 'tests/forecast_critic_reader_09_receipt.json').read_text())[path]

def before_forecast_critic_reader_09(root, path, raw):
    row = _receipt(root, path)
    if not row:
        return raw
    assert _identity(raw) == row['after'], path
    for change in reversed(row['changes']):
        new = change['new'].encode()
        assert raw.count(new) == 1, path
        raw = raw.replace(new, change['old'].encode(), 1)
    assert _identity(raw) == row['before'], path
    return raw

def forecast_critic_reader_09_hash(root, path, expected, algorithm):
    row = _receipt(root, path)
    if not row:
        return expected
    assert row['before'][algorithm] == expected, path
    return row['after'][algorithm]
