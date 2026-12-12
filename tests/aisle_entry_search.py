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
    department = department_store_routes_receipt(root)
    assert row['after'][algorithm] == department['before'][algorithm], path
    margin = store_layout_margin_receipt(root)
    assert department['after'][algorithm] == margin['before'][algorithm], path
    selection = store_layout_selection_receipt(root)
    assert margin['after'][algorithm] == selection['before'][algorithm], path
    scenario = store_layout_scenario_receipt(root)
    assert selection['after'][algorithm] == scenario['before'][algorithm], path
    solver = store_layout_solver_receipt(root)
    assert scenario['after'][algorithm] == solver['before'][algorithm], path
    zone = store_layout_zone_capacity_receipt(root)
    assert solver['after'][algorithm] == zone['before'][algorithm], path
    connector = store_layout_shared_connector_receipt(root)
    assert zone['after'][algorithm] == connector['before'][algorithm], path
    catchment = store_layout_catchment_receipt(root)
    assert connector['after'][algorithm] == catchment['before'][algorithm], path
    return catchment['after'][algorithm]


def before_aisle_entry_search(root, path, raw):
    if path != PATH:
        return raw
    raw = before_department_store_routes(root, path, raw)
    row = receipt(root)
    assert identities(raw) == row['after'], path
    inserted = row['insertion'].encode()
    assert raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert identities(previous) == row['before'], path
    return previous

def department_store_routes_receipt(root):
    row = json.loads((root / 'tests/department_store_routes_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_department_store_routes(root, path, raw):
    if path != PATH:
        return raw
    raw = before_store_layout_margin(root, path, raw)
    row = department_store_routes_receipt(root)
    assert identities(raw) == row['after'], path
    for insertion in row['insertions']:
        block = insertion.encode()
        assert raw.count(block) == 1, path
        raw = raw.replace(block, b'', 1)
    assert identities(raw) == row['before'], path
    return raw


def store_layout_margin_receipt(root):
    row = json.loads((root / 'tests/store_layout_margin_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_store_layout_margin(root, path, raw):
    if path != PATH:
        return raw
    raw = before_store_layout_selection(root, path, raw)
    row = store_layout_margin_receipt(root)
    assert identities(raw) == row['after'], path
    inserted = row['insertion'].encode()
    assert raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert identities(previous) == row['before'], path
    return previous


def store_layout_selection_receipt(root):
    row = json.loads((root / 'tests/store_layout_selection_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_store_layout_selection(root, path, raw):
    if path != PATH:
        return raw
    raw = before_store_layout_scenario(root, path, raw)
    row = store_layout_selection_receipt(root)
    assert identities(raw) == row['after'], path
    inserted = row['insertion'].encode()
    assert raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert identities(previous) == row['before'], path
    return previous


def store_layout_scenario_receipt(root):
    row = json.loads((root / 'tests/store_layout_scenario_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_store_layout_scenario(root, path, raw):
    if path != PATH:
        return raw
    raw = before_store_layout_solver(root, path, raw)
    row = store_layout_scenario_receipt(root)
    assert identities(raw) == row['after'], path
    inserted = row['insertion'].encode()
    assert raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert identities(previous) == row['before'], path
    return previous


def store_layout_solver_receipt(root):
    row = json.loads((root / 'tests/store_layout_solver_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_store_layout_solver(root, path, raw):
    if path != PATH:
        return raw
    raw = before_store_layout_zone_capacity(root, path, raw)
    row = store_layout_solver_receipt(root)
    assert identities(raw) == row['after'], path
    inserted = row['insertion'].encode()
    assert raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert identities(previous) == row['before'], path
    return previous


def store_layout_zone_capacity_receipt(root):
    row = json.loads((root / 'tests/store_layout_zone_capacity_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_store_layout_zone_capacity(root, path, raw):
    if path != PATH:
        return raw
    raw = before_store_layout_shared_connector(root, path, raw)
    row = store_layout_zone_capacity_receipt(root)
    assert identities(raw) == row['after'], path
    inserted = row['insertion'].encode()
    assert raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert identities(previous) == row['before'], path
    return previous


def store_layout_shared_connector_receipt(root):
    row = json.loads((root / 'tests/store_layout_shared_connector_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_store_layout_shared_connector(root, path, raw):
    if path != PATH:
        return raw
    raw = before_store_layout_catchment(root, path, raw)
    row = store_layout_shared_connector_receipt(root)
    inserted = row['insertion'].encode()
    assert identities(raw) == row['after'] and raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert identities(previous) == row['before'], path
    return previous


def store_layout_catchment_receipt(root):
    row = json.loads((root / 'tests/store_layout_catchment_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_store_layout_catchment(root, path, raw):
    if path != PATH:
        return raw
    row = store_layout_catchment_receipt(root)
    inserted = row['insertion'].encode()
    assert identities(raw) == row['after'] and raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert identities(previous) == row['before'], path
    return previous
