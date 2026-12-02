from hashlib import sha256
import json
from pathlib import Path

import pytest

from hasterad_mapping_revision import HASTERAD_MAPPING, before_hasterad_mapping, hasterad_mapping_hash
from prose_preservation import before_hasterad_full_prose

ROOT = Path(__file__).resolve().parents[1]


def test_exact_reversible_mapping_revision_and_historical_chain():
    current = (ROOT / HASTERAD_MAPPING).read_bytes()
    old = before_hasterad_mapping(ROOT, HASTERAD_MAPPING, current)
    assert hasterad_mapping_hash(ROOT, HASTERAD_MAPPING, sha256(old).hexdigest(), 'sha256') == sha256(current).hexdigest()
    older = before_hasterad_full_prose(ROOT, HASTERAD_MAPPING, current)
    row = json.loads((ROOT / 'tests/hasterad_full_prose_hashes.json').read_text())['files'][HASTERAD_MAPPING]
    assert sha256(old).hexdigest() == row['after']['sha256']
    assert sha256(older).hexdigest() == row['before']['sha256']
    with pytest.raises(AssertionError):
        before_hasterad_mapping(ROOT, HASTERAD_MAPPING, current+b'\n')


def test_mapping_keeps_fixed_input_and_distinguishes_the_evaluation():
    text = (ROOT / HASTERAD_MAPPING).read_text()
    for term in ('4品から2品を残す全6案', '5つの選択肢の確率が各20%', '各モデルは自分が計算した選択確率', 'どちらが実際の需要や粗利をよく予測できるかを示しません'):
        assert term in text
