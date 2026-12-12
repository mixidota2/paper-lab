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
    prefix = observed_order_prefix_receipt(root)
    assert cutoff['after'][algorithm] == prefix['before'][algorithm], path
    promotion = promotion_plan_cutoff_receipt(root)
    assert prefix['after'][algorithm] == promotion['before'][algorithm], path
    inspections = inspection_budget_receipt(root)
    assert promotion['after'][algorithm] == inspections['before'][algorithm], path
    skip = inspection_skip_cost_receipt(root)
    assert inspections['after'][algorithm] == skip['before'][algorithm], path
    markdown = markdown_assignment_receipt(root)
    assert skip['after'][algorithm] == markdown['before'][algorithm], path
    product = product_code_as_of_receipt(root)
    assert markdown['after'][algorithm] == product['before'][algorithm], path
    coverage = forecast_coverage_receipt(root)
    assert product['after'][algorithm] == coverage['before'][algorithm], path
    return coverage['after'][algorithm]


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
    raw = before_observed_order_prefix(root, path, raw)
    row = order_time_inventory_receipt(root)
    assert ids(raw) == row['after'], path
    block = row['insertion'].encode()
    assert raw.count(block) == 1, path
    prior = raw.replace(block, b'', 1)
    assert ids(prior) == row['before'], path
    return prior

def observed_order_prefix_receipt(root):
    row = json.loads((root / 'tests/observed_order_prefix_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_observed_order_prefix(root, path, raw):
    if path != PATH:
        return raw
    raw = before_promotion_plan_cutoff(root, path, raw)
    row = observed_order_prefix_receipt(root)
    block = row['insertion'].encode()
    assert ids(raw) == row['after'] and raw.count(block) == 1, path
    prior = raw.replace(block, b'', 1)
    assert ids(prior) == row['before'], path
    return prior


def promotion_plan_cutoff_receipt(root):
    row = json.loads((root / 'tests/promotion_plan_cutoff_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_promotion_plan_cutoff(root, path, raw):
    if path != PATH:
        return raw
    raw = before_inspection_budget(root, path, raw)
    row = promotion_plan_cutoff_receipt(root)
    block = row['insertion'].encode()
    assert ids(raw) == row['after'] and raw.count(block) == 1, path
    prior = raw.replace(block, b'', 1)
    assert ids(prior) == row['before'], path
    return prior


def inspection_budget_receipt(root):
    row = json.loads((root / 'tests/inspection_budget_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_inspection_budget(root, path, raw):
    if path != PATH:
        return raw
    raw = before_inspection_skip_cost(root, path, raw)
    row = inspection_budget_receipt(root)
    block = row['insertion'].encode()
    assert ids(raw) == row['after'] and raw.count(block) == 1, path
    prior = raw.replace(block, b'', 1)
    assert ids(prior) == row['before'], path
    return prior



def inspection_skip_cost_receipt(root):
    row = json.loads((root / 'tests/inspection_skip_cost_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_inspection_skip_cost(root, path, raw):
    if path != PATH:
        return raw
    raw = before_markdown_assignment(root, path, raw)
    row = inspection_skip_cost_receipt(root)
    block = row['insertion'].encode()
    assert ids(raw) == row['after'] and raw.count(block) == 1, path
    prior = raw.replace(block, b'', 1)
    assert ids(prior) == row['before'], path
    return prior


def markdown_assignment_receipt(root):
    row = json.loads((root / 'tests/markdown_assignment_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_markdown_assignment(root, path, raw):
    if path != PATH:
        return raw
    raw = before_product_code_as_of(root, path, raw)
    row = markdown_assignment_receipt(root)
    block = row['insertion'].encode()
    assert ids(raw) == row['after'] and raw.count(block) == 1, path
    prior = raw.replace(block, b'', 1)
    assert ids(prior) == row['before'], path
    return prior


def product_code_as_of_receipt(root):
    row = json.loads((root / 'tests/product_code_as_of_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_product_code_as_of(root, path, raw):
    if path != PATH:
        return raw
    raw = before_forecast_coverage(root, path, raw)
    row = product_code_as_of_receipt(root)
    block = row['insertion'].encode()
    assert ids(raw) == row['after'] and raw.count(block) == 1, path
    prior = raw.replace(block, b'', 1)
    assert ids(prior) == row['before'], path
    return prior


def forecast_coverage_receipt(root):
    row = json.loads((root / 'tests/forecast_coverage_receipt.json').read_text())
    assert row['path'] == PATH
    return row


def before_forecast_coverage(root, path, raw):
    if path != PATH:
        return raw
    row = forecast_coverage_receipt(root)
    inserted = row['insertion'].encode()
    assert ids(raw) == row['after'] and raw.count(inserted) == 1, path
    previous = raw.replace(inserted, b'', 1)
    assert ids(previous) == row['before'], path
    return previous
