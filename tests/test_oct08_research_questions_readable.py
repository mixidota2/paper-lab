"""Keep the original 8 October snapshot and expose its complete reading copy."""

from collections import Counter
import hashlib
from pathlib import Path
import re
import subprocess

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
    def printed_ids(text):
        return Counter(re.findall(identifiers, re.sub(r'\]\(https://[^)\n]+\)', ']', text)))
    assert printed_ids(readable) == printed_ids(original)
    assert "後日のLab" in readable
    assert "容量価格のペナルティは含みません" in readable


def test_december_source_review_leaves_the_historical_copy_and_other_topics_unchanged():
    base = "d298d909cf006ffac768f3b9ff77e6632a67fa19"
    original = ORIGINAL.read_bytes()
    prior = subprocess.check_output(
        ["git", "show", f"{base}:{READABLE.relative_to(ROOT)}"], cwd=ROOT
    )
    new = READABLE.read_bytes()
    start = b'<a id="thread-generative-rec-vs-retrieval"></a>'
    end = b'<a id="thread-when-complex-ranking-is-worth-it"></a>'

    assert original == subprocess.check_output(
        ["git", "show", f"{base}:{ORIGINAL.relative_to(ROOT)}"], cwd=ROOT
    )
    assert prior.split(start)[0] == new.split(start)[0]
    assert prior.split(end)[1] == new.split(end)[1]
    old_section, new_section = (raw.split(start)[1].split(end)[0] for raw in (prior, new))
    assert old_section != new_section
    assert hashlib.sha256(new_section).hexdigest() == "a3ac8b625ee715851bcd1362b91eccbc8b91c1118cfcecf65b8775421ed40d01"
    assert Counter(re.findall(rb"\b\d{4}\.\d{5}(?:v\d+)?\b", prior)) == Counter(
        re.findall(rb"\b\d{4}\.\d{5}(?:v\d+)?\b", original)
    )

    section = new_section.decode()
    for phrase in (
        "89 msは、新方式の候補取得サービス",
        "投稿者のコードと動画の一段目のコード",
        "二つの経路が後段へ渡すものは、どちらも動画",
        "HiGRとOGRも、あらかじめコンテンツに付けた階層型のコードを使います",
        "利用者当たりのGMVが9.74%",
        "同じハードウェア予算で三段階すべてを終えた",
    ):
        assert phrase in section
