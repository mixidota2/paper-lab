"""Apply only the review record for the three replaced article summaries."""
from hashlib import sha256
import json

SLUGS = ('assortment-observation-budget', 'deepstock-policy-regularized-inventory-drl', 'shelf-placement-options')
PATHS = {f'papers/{s}/lab.yaml' for s in SLUGS}


def catalog_summary_rows(root):
    rows = json.loads((root/'tests/catalog_summary_receipt.json').read_text())
    assert rows.keys() == PATHS
    return rows


def catalog_summary_hash(root, path, expected, algorithm='sha256'):
    if path not in PATHS:
        return expected
    row = catalog_summary_rows(root)[path]
    assert expected == row['before'][algorithm], path
    return row['after'][algorithm]


def before_catalog_summary(root, path, current):
    if path not in PATHS:
        return current
    row = catalog_summary_rows(root)[path]
    assert sha256(current).hexdigest() == row['after']['sha256'], path
    original_field, final_field = row['old'].encode(), row['new'].encode()
    assert current.count(final_field) == 1, path
    previous = current.replace(final_field, original_field, 1)
    assert sha256(previous).hexdigest() == row['before']['sha256'], path
    return previous
