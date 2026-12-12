"""Verify the exact reviewed Stockout substitution bytes before replaying the previous revision."""
import json
from functools import lru_cache

from paper_result_overviews import ids


@lru_cache(maxsize=1)
def stockout_reader_07_receipt(root):
    return json.loads((root / 'tests/stockout_reader_07.json').read_bytes())


def before_stockout_reader_07(root, path, raw):
    if not path.startswith('papers/stockout-substitution-likelihood/'):
        return raw
    row = stockout_reader_07_receipt(root).get(path)
    if row is None:
        return raw
    assert ids(raw) == row['after'], path
    lines = raw.decode().splitlines(keepends=True)
    for start, stop, prior in reversed(row['prior_spans']):
        lines[start:stop] = [prior]
    previous = ''.join(lines).encode()
    assert ids(previous) == row['before'], path
    return previous


def stockout_reader_07_hash(root, path, expected, algorithm):
    if not path.startswith('papers/stockout-substitution-likelihood/'):
        return expected
    row = stockout_reader_07_receipt(root).get(path)
    if row is None:
        return expected
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
