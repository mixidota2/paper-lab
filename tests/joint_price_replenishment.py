"""Check the sole new section and restore the reviewed replenishment guide."""
from hashlib import sha1, sha256
import json

PATH = 'guides/forecast-to-replenishment.md'


def receipt(root):
    r = json.loads((root / 'tests/joint_price_replenishment_receipt.json').read_text())
    assert r['path'] == PATH
    return r


def ids(data):
    return {'sha256': sha256(data).hexdigest(),
            'blob': sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()}


def joint_price_replenishment_hash(root, path, expected, algorithm):
    if path != PATH:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_joint_price_replenishment(root, path, raw):
    if path != PATH:
        return raw
    row = receipt(root)
    assert ids(raw) == row['after'], path
    addition = row['insertion'].encode()
    assert raw.count(addition) == 1, path
    previous = raw.replace(addition, b'', 1)
    assert ids(previous) == row['before'], path
    return previous
