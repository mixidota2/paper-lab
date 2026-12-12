"""Keep the prior guide byte-exact when verifying the new worked example."""
from hashlib import sha1, sha256
import json

PATH = 'guides/shelf-decisions.md'


def ids(raw):
    return {
        'sha256': sha256(raw).hexdigest(),
        'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest(),
    }


def receipt(root):
    row = json.loads((root / 'tests/shelf_facing_width_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_shelf_facing_width(root, path, raw):
    if path != PATH:
        return raw
    row = receipt(root)
    assert ids(raw) == row['after'], path
    insertion = row['insertion'].encode()
    assert raw.count(insertion) == 1, path
    restored = raw.replace(insertion, b'', 1)
    assert ids(restored) == row['before'], path
    return restored


def shelf_facing_width_hash(root, path, expected, algorithm):
    if path != PATH:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]
