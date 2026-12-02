from hashlib import sha256
import json
from pathlib import Path

import pytest

from hasterad_evidence_revision import HASTERAD_EVIDENCE, before_hasterad_evidence, hasterad_evidence_hash
from prose_preservation import before_hasterad_full_prose

ROOT = Path(__file__).resolve().parents[1]


def test_exact_reversible_evidence_revision_and_historical_chain():
    current = (ROOT / HASTERAD_EVIDENCE).read_bytes()
    old = before_hasterad_evidence(ROOT, HASTERAD_EVIDENCE, current)
    assert hasterad_evidence_hash(ROOT, HASTERAD_EVIDENCE, sha256(old).hexdigest(), 'sha256') == sha256(current).hexdigest()
    older = before_hasterad_full_prose(ROOT, HASTERAD_EVIDENCE, current)
    row = json.loads((ROOT / 'tests/hasterad_full_prose_hashes.json').read_text())['files'][HASTERAD_EVIDENCE]
    assert sha256(old).hexdigest() == row['after']['sha256']
    assert sha256(older).hexdigest() == row['before']['sha256']
    with pytest.raises(AssertionError):
        before_hasterad_evidence(ROOT, HASTERAD_EVIDENCE, current+b'\n')


def test_evidence_keeps_pool_and_store_evaluations_separate():
    current = (ROOT / HASTERAD_EVIDENCE).read_text()
    pooled, stores = current.split('#### 1店舗ずつ推定する場合：表4',1)
    for term in ('54店舗の週次データをまとめて', '計100通り', '24通り', '9.8%', '17.8%', '99.6%'):
        assert term in pooled
    for term in ('54店舗を一つずつ', '各店で10通り', '16.5%', '12.2%', '10.9%', '99.6%', '増益率ではなく'):
        assert term in stores
