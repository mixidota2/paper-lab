"""Reverse the reviewed sidebar before verifying any previous guide revision."""
from hashlib import sha256
import json

PATH = 'guides/shelf-decisions.md'
ANCHOR = 'cainz-category-shelf-counts-pilot'


def receipt(root):
    row = json.loads((root / 'tests/cainz_category_shelf_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def cainz_category_shelf_hash(root, path, expected, algorithm):
    if path != PATH:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_cainz_category_shelf(root, path, current):
    if path != PATH:
        return current
    row = receipt(root)
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    marker = row['marker'].encode()
    anchor = f'<span id="{ANCHOR}"></span>\n'.encode()
    assert current.count(anchor) == current.count(marker) == 1, path
    start, stop = current.index(anchor), current.index(marker)
    assert start < stop and sha256(current[start:stop]).hexdigest() == row['insertion_sha256'], path
    previous = current[:start] + current[stop:]
    assert sha256(previous).hexdigest() == row['before']['sha256'], path
    return previous
