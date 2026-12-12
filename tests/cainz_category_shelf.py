"""Reverse the reviewed sidebar before verifying any previous guide revision."""
from hashlib import sha1, sha256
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
    after = row['after'][algorithm]
    display = display_stock_receipt(root)
    assert after == display['before'][algorithm], path
    hermans = hermans_transactions_receipt(root)
    assert display['after'][algorithm] == hermans['before'][algorithm], path
    reynolds = reynolds_receipt(root)
    assert hermans['after'][algorithm] == reynolds['before'][algorithm], path
    study = shelf_cart_touch_receipt(root)
    assert reynolds['after'][algorithm] == study['before'][algorithm], path
    from shelf_facing_width import shelf_facing_width_hash
    return shelf_facing_width_hash(root, path, study['after'][algorithm], algorithm)


def before_cainz_category_shelf(root, path, current):
    if path != PATH:
        return current
    current = before_display_stock(root, path, current)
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


def display_stock_receipt(root):
    row = json.loads((root / 'tests/display_stock_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def read_ids(raw):
    return {'sha256': sha256(raw).hexdigest(),
            'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}


def before_display_stock(root, path, raw):
    if path != PATH:
        return raw
    raw = before_reynolds(root, path, raw)
    raw = before_hermans_transactions(root, path, raw)
    row = display_stock_receipt(root)
    assert read_ids(raw) == row['after'], path
    section = row['insertion'].encode()
    assert raw.count(section) == 1, path
    previous = raw.replace(section, b'', 1)
    assert read_ids(previous) == row['before'], path
    return previous

def hermans_transactions_receipt(root):
    row = json.loads((root / 'tests/shelf_hermans_transactions_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_hermans_transactions(root, path, raw):
    if path != PATH:
        return raw
    row = hermans_transactions_receipt(root)
    assert read_ids(raw) == row['after'], path
    for change in row['replacements']:
        after, before = change['after'].encode(), change['before'].encode()
        assert raw.count(after) == 1, path
        raw = raw.replace(after, before, 1)
    assert read_ids(raw) == row['before'], path
    return raw

def reynolds_receipt(root):
    row = json.loads((root / 'tests/shelf_reynolds_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_reynolds(root, path, raw):
    if path != PATH:
        return raw
    raw = before_shelf_cart_touch(root, path, raw)
    row = reynolds_receipt(root)
    assert read_ids(raw) == row['after'], path
    for text in row['insertions']:
        quoted = text.encode()
        assert raw.count(quoted) == 1, path
        raw = raw.replace(quoted, b'', 1)
    assert read_ids(raw) == row['before'], path
    return raw


def shelf_cart_touch_receipt(root):
    row = json.loads((root / 'tests/shelf_cart_touch_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_shelf_cart_touch(root, path, raw):
    if path != PATH:
        return raw
    from shelf_facing_width import before_shelf_facing_width
    raw = before_shelf_facing_width(root, path, raw)
    row = shelf_cart_touch_receipt(root)
    assert read_ids(raw) == row['after'], path
    for value in row['insertions']:
        insertion = value.encode()
        assert raw.count(insertion) == 1, path
        raw = raw.replace(insertion, b'', 1)
    assert read_ids(raw) == row['before'], path
    return raw
