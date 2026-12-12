"""Verify the exact reviewed QuaSID bytes before replaying the previous revision."""
import json
from functools import lru_cache

from paper_result_overviews import ids


@lru_cache(maxsize=1)
def quasid_reader_04_receipt(root):
    return json.loads((root / 'tests/quasid_reader_04.json').read_bytes())


def before_quasid_reader_04(root, path, raw):
    if not path.startswith('papers/quasid-collision-qualified-sid/'):
        return raw
    row = quasid_reader_04_receipt(root).get(path)
    if row is None:
        return raw
    assert ids(raw) == row['after'], path
    lines = raw.decode().splitlines(keepends=True)
    for start, stop, prior in reversed(row['prior_spans']):
        lines[start:stop] = [prior]
    previous = ''.join(lines).encode()
    assert ids(previous) == row['before'], path
    return previous


def quasid_reader_04_hash(root, path, expected, algorithm):
    if not path.startswith('papers/quasid-collision-qualified-sid/'):
        return expected
    row = quasid_reader_04_receipt(root).get(path)
    if row is None:
        return expected
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
