"""Keep the prior EXAONE prose identities and validate the current wording."""
from hashlib import sha1, sha256
import json

PAPER = 'papers/exaone-demand-routed-tsfm'
PATHS = {f'{PAPER}/README.md', f'{PAPER}/lab.yaml'}

def ids(raw):
    return {'sha256': sha256(raw).hexdigest(),
            'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}

def receipt(root, path):
    if path not in PATHS:
        return None
    rows = json.loads((root / 'tests/exaone_retail_reader_receipt.json').read_text())
    assert rows.keys() == PATHS
    return rows[path]

def before_exaone_retail_reader(root, path, raw):
    row = receipt(root, path)
    if not row:
        return raw
    assert ids(raw) == row['after'], path
    for change in reversed(row['changes']):
        new = change['new'].encode()
        assert raw.count(new) == 1, path
        raw = raw.replace(new, change['old'].encode(), 1)
    assert ids(raw) == row['before'], path
    return raw

def exaone_retail_reader_hash(root, path, expected, algorithm):
    row = receipt(root, path)
    if not row:
        return expected
    assert row['before'][algorithm] == expected, path
    return row['after'][algorithm]
