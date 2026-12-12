"""Verify the exact reviewed GRACE bytes before replaying the previous revision."""
import json
from functools import lru_cache

from paper_result_overviews import ids


@lru_cache(maxsize=1)
def grace_reader_06_receipt(root):
    return json.loads((root / 'tests/grace_reader_06.json').read_bytes())


def before_grace_reader_06(root, path, raw):
    if not path.startswith('papers/grace-meta-ads-gtm-serving/'):
        return raw
    row = grace_reader_06_receipt(root).get(path)
    if row is None:
        return raw
    assert ids(raw) == row['after'], path
    lines = raw.decode().splitlines(keepends=True)
    for start, stop, prior in reversed(row['prior_spans']):
        lines[start:stop] = [prior]
    previous = ''.join(lines).encode()
    assert ids(previous) == row['before'], path
    return previous


def grace_reader_06_hash(root, path, expected, algorithm):
    if not path.startswith('papers/grace-meta-ads-gtm-serving/'):
        return expected
    row = grace_reader_06_receipt(root).get(path)
    if row is None:
        return expected
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
