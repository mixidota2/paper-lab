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
    after = row['after'][algorithm]
    extension = kraft_heinz_receipt(root)
    assert after == extension['before'][algorithm], path
    after = extension['after'][algorithm]
    cutoff = order_time_inventory_receipt(root)
    assert after == cutoff['before'][algorithm], path
    return cutoff['after'][algorithm]


def before_joint_price_replenishment(root, path, raw):
    if path != PATH:
        return raw
    raw = before_kraft_heinz_pilot(root, path, raw)
    row = receipt(root)
    assert ids(raw) == row['after'], path
    addition = row['insertion'].encode()
    assert raw.count(addition) == 1, path
    previous = raw.replace(addition, b'', 1)
    assert ids(previous) == row['before'], path
    return previous


def kraft_heinz_receipt(root):
    row = json.loads((root / 'tests/kraft_heinz_shelf_pilot_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_kraft_heinz_pilot(root, path, raw):
    if path != PATH:
        return raw
    raw = before_order_time_inventory(root, path, raw)
    row = kraft_heinz_receipt(root)
    assert ids(raw) == row['after'], path
    block = row['insertion'].encode()
    assert raw.count(block) == 1, path
    prior = raw.replace(block, b'', 1)
    assert ids(prior) == row['before'], path
    return prior


def order_time_inventory_receipt(root):
    row = json.loads((root / 'tests/order_time_inventory_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_order_time_inventory(root, path, raw):
    if path != PATH:
        return raw
    row = order_time_inventory_receipt(root)
    assert ids(raw) == row['after'], path
    block = row['insertion'].encode()
    assert raw.count(block) == 1, path
    prior = raw.replace(block, b'', 1)
    assert ids(prior) == row['before'], path
    return prior
