"""Validate the aisle-entry source note and reconstruct the exact prior guide."""
from hashlib import sha1, sha256
import json

PATH = 'guides/store-layout-fixed-counts.md'


def receipt(root):
    row = json.loads((root / 'tests/aisle_entry_search_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def identities(raw):
    return {'sha256': sha256(raw).hexdigest(),
            'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}


def aisle_entry_search_hash(root, path, expected, algorithm):
    if path != PATH:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_aisle_entry_search(root, path, raw):
    if path != PATH:
        return raw
    row = receipt(root)
    assert identities(raw) == row['after'], path
    inserted = row['insertion'].encode()
    assert raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert identities(previous) == row['before'], path
    return previous
