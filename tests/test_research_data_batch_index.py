"""Keep the September archive links complete, without replacing archived text."""
import json
from pathlib import Path
import re

import pytest

from research_notes_reader_revision import README, before_batch_index, before_research_questions_link, identity

ROOT = Path(__file__).resolve().parents[1]


def test_all_six_readable_editions_and_their_originals_are_linked():
    raw = (ROOT / README).read_bytes()
    row = json.loads((ROOT / 'tests/research_data_batch_index.json').read_text())
    added = row['addition']
    revised = sorted(p.name for p in ROOT.glob('BATCH-2026-09-*-readable.md'))
    assert len(revised) == 6
    expected = [p for name in revised for p in (name, name.replace('-readable.md', '.md'))]
    linked = re.findall(r'\(\.\./(BATCH-[^)]+\.md)\)', added)
    assert linked == expected
    for name in linked:
        assert (ROOT / name).is_file(), name
    old = before_batch_index(ROOT, raw)
    assert identity(old, 'blob') == row['before']['blob']
    assert before_research_questions_link(ROOT, old) != old
    for wrong in (old, raw + b'\n', raw.replace(revised[0].encode(), b'wrong.md', 1)):
        with pytest.raises(AssertionError):
            before_batch_index(ROOT, wrong)
