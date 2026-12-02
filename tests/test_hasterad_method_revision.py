from hashlib import sha256
import json
from pathlib import Path

import pytest

from hasterad_method_revision import HASTERAD_METHOD, before_hasterad_method, hasterad_method_hash
from prose_preservation import before_hasterad_full_prose

ROOT = Path(__file__).resolve().parents[1]


def test_exact_reversible_method_revision_and_historical_chain():
    current = (ROOT / HASTERAD_METHOD).read_bytes()
    old = before_hasterad_method(ROOT, HASTERAD_METHOD, current)
    assert hasterad_method_hash(ROOT, HASTERAD_METHOD, sha256(old).hexdigest(), 'sha256') == sha256(current).hexdigest()
    older = before_hasterad_full_prose(ROOT, HASTERAD_METHOD, current)
    row = json.loads((ROOT / 'tests/hasterad_full_prose_hashes.json').read_text())['files'][HASTERAD_METHOD]
    assert sha256(old).hexdigest() == row['after']['sha256']
    assert sha256(older).hexdigest() == row['before']['sha256']
    with pytest.raises(AssertionError):
        before_hasterad_method(ROOT, HASTERAD_METHOD, current+b'\n')


def test_method_separates_model_selection_and_profit_evaluation():
    text = (ROOT / HASTERAD_METHOD).read_text()
    assert '対数尤度で選びます' in text
    assert '最終的な需要を推定するモデルではありません' in text
    assert '実店舗で品ぞろえを変えた結果ではありません' in text
    assert 'Labは販売記録から木を推定せず' in text
