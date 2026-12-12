"""Verify the exact reviewed Ono bytes before replaying the previous revision."""
import json
from functools import lru_cache

from paper_result_overviews import ids


@lru_cache(maxsize=1)
def ono_inventory_reader_03_receipt(root):
    return json.loads((root / 'tests/ono_inventory_reader_03.json').read_bytes())


def before_ono_inventory_reader_03(root, path, raw):
    if not path.startswith('papers/ono-inventory-forecast-selection/'):
        return raw
    row = ono_inventory_reader_03_receipt(root).get(path)
    if row is None:
        return raw
    assert ids(raw) == row['after'], path
    lines = raw.decode().splitlines(keepends=True)
    for start, stop, prior in reversed(row['prior_spans']):
        lines[start:stop] = [prior]
    previous = ''.join(lines).encode()
    assert ids(previous) == row['before'], path
    return previous


def ono_inventory_reader_03_hash(root, path, expected, algorithm):
    if not path.startswith('papers/ono-inventory-forecast-selection/'):
        return expected
    row = ono_inventory_reader_03_receipt(root).get(path)
    if row is None:
        return expected
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
