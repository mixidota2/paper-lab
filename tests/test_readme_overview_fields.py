"""Only the reviewed README change can map to the prior catalog edition."""
import hashlib
import json
from pathlib import Path

import pytest
from prose_preservation import before_readme_catalog_126, before_readme_catalog_125, before_readme_catalog_124, before_readme_overview_fields, readme_overview_fields_hash

ROOT = Path(__file__).resolve().parents[1]
PATH = 'README.md'


def identity(raw, alg):
    if alg == 'sha256':
        return hashlib.sha256(raw).hexdigest()
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


@pytest.mark.parametrize('alg', ('sha256', 'blob'))
def test_exact_reviewed_section_keeps_previous_catalog_identity(alg):
    row = json.loads((ROOT/'tests/root_readme_overview_fields_hashes.json').read_text())
    previous_catalog = json.loads((ROOT/'tests/root_readme_catalog_123_hashes.json').read_text())
    current_bytes = (ROOT/PATH).read_bytes()
    latest = before_readme_catalog_126(ROOT, PATH, current_bytes)
    with pytest.raises(AssertionError):
        before_readme_catalog_126(ROOT, PATH, current_bytes+b'\n')
    with pytest.raises(AssertionError):
        before_readme_catalog_126(ROOT, PATH, latest)
    added_receipt=json.loads((ROOT/'tests/root_readme_catalog_125_hashes.json').read_text())
    current=before_readme_catalog_125(ROOT, PATH, latest)
    assert identity(latest,alg)==added_receipt['after'][alg]
    assert identity(current,alg)==added_receipt['before'][alg]
    with pytest.raises(AssertionError):
        before_readme_catalog_125(ROOT, PATH, latest+b'\n')
    with pytest.raises(AssertionError):
        before_readme_catalog_125(ROOT, PATH, current)
    count_receipt=json.loads((ROOT/'tests/root_readme_catalog_124_hashes.json').read_text())
    raw = before_readme_catalog_124(ROOT, PATH, current)
    assert identity(current,alg)==count_receipt['after'][alg]
    assert identity(raw,alg)==count_receipt['before'][alg]==row['after'][alg]
    with pytest.raises(AssertionError):
        before_readme_catalog_124(ROOT, PATH, current+b'\n')
    with pytest.raises(AssertionError):
        before_readme_catalog_124(ROOT, PATH, raw)
    prior = before_readme_overview_fields(ROOT, PATH, raw)
    assert row['before'][alg] == identity(prior, alg) == previous_catalog['after'][alg]
    assert readme_overview_fields_hash(ROOT, PATH, identity(prior, alg), alg) == identity(raw, alg)
    for wrong in ('0'*len(row['after'][alg]), row['after'][alg]):
        with pytest.raises(AssertionError):
            readme_overview_fields_hash(ROOT, PATH, wrong, alg)
    with pytest.raises(AssertionError):
        before_readme_overview_fields(ROOT, PATH, raw + b'\n')
    with pytest.raises(AssertionError):
        before_readme_overview_fields(ROOT, PATH, prior)
    assert before_readme_overview_fields(ROOT, 'other.md', b'untouched') == b'untouched'
