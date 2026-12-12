"""Verify the exact reviewed VN2 diagrams bytes before replaying the previous revision."""
import json
from functools import lru_cache

from paper_result_overviews import ids


@lru_cache(maxsize=1)
def vn2_diagram_08_receipt(root):
    return json.loads((root / 'tests/vn2_diagram_08.json').read_bytes())


def before_vn2_diagram_08(root, path, raw):
    if not path.startswith('papers/vn2-stockout-catboost/'):
        return raw
    row = vn2_diagram_08_receipt(root).get(path)
    if row is None:
        return raw
    assert ids(raw) == row['after'], path
    lines = raw.decode().splitlines(keepends=True)
    for start, stop, prior in reversed(row['prior_spans']):
        lines[start:stop] = [prior]
    previous = ''.join(lines).encode()
    assert ids(previous) == row['before'], path
    return previous


def vn2_diagram_08_hash(root, path, expected, algorithm):
    if not path.startswith('papers/vn2-stockout-catboost/'):
        return expected
    row = vn2_diagram_08_receipt(root).get(path)
    if row is None:
        return expected
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
