from hashlib import sha256
import json
from pathlib import Path

import pytest

from hasterad_readme_revision import HASTERAD_README, before_hasterad_readme, hasterad_readme_hash
from prose_preservation import before_hasterad_full_prose
from paper_result_overviews import before_paper_result_overview

ROOT = Path(__file__).resolve().parents[1]


def test_exact_reversible_readme_revision_and_historical_chain():
    current = before_paper_result_overview(ROOT, HASTERAD_README, (ROOT / HASTERAD_README).read_bytes())
    old = before_hasterad_readme(ROOT, HASTERAD_README, current)
    assert hasterad_readme_hash(ROOT, HASTERAD_README, sha256(old).hexdigest(), 'sha256') == sha256(current).hexdigest()
    older = before_hasterad_full_prose(ROOT, HASTERAD_README, current)
    row = json.loads((ROOT / 'tests/hasterad_full_prose_hashes.json').read_text())['files'][HASTERAD_README]
    assert sha256(old).hexdigest() == row['after']['sha256']
    assert sha256(older).hexdigest() == row['before']['sha256']
    with pytest.raises(AssertionError):
        before_hasterad_readme(ROOT, HASTERAD_README, current+b'\n')
