"""Keep the original 8 October snapshot and expose its complete reading copy."""

from collections import Counter
from pathlib import Path
import re

import pytest

from research_notes_reader_revision import (
    README,
    RESEARCH_QUESTIONS_NEW,
    RESEARCH_QUESTIONS_OLD,
    before_batch_index,
    before_research_questions_link,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research-data"
ORIGINAL = DATA / "research-questions-2026-10-08.md"
READABLE = DATA / "research-questions-2026-10-08-readable.md"


def test_index_exposes_both_versions_and_reverses_only_reviewed_edit():
    current = before_batch_index(ROOT, (ROOT / README).read_bytes())
    prior = before_research_questions_link(ROOT, current)
    assert prior.replace(RESEARCH_QUESTIONS_OLD, RESEARCH_QUESTIONS_NEW, 1) == current
    for path in (ORIGINAL, READABLE):
        assert f"]({path.name})".encode() in current
        assert path.is_file()
    for unexpected in (current + b" ", current + RESEARCH_QUESTIONS_NEW, prior):
        with pytest.raises(AssertionError):
            before_research_questions_link(ROOT, unexpected)


def test_readable_copy_contains_all_questions_and_sources():
    original, readable = (path.read_text() for path in (ORIGINAL, READABLE))
    anchors = r'<a id="([^"]+)">'
    headings = r'^## (.+)$'
    identifiers = r'\b\d{4}\.\d{5}(?:v\d+)?\b'
    assert re.findall(anchors, readable) == re.findall(anchors, original)
    assert len(re.findall(anchors, readable)) == 8
    assert re.findall(headings, readable, re.M) == re.findall(headings, original, re.M)
    assert Counter(re.findall(identifiers, readable)) == Counter(re.findall(identifiers, original))
    assert "後日のLab" in readable
    assert "容量価格のペナルティは含みません" in readable
