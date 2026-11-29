"""Keep the texts written at the time distinct from the new reading copies."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess

import pytest

from test_supply_catalog import before_oct29_reader_index

BASE = "bc485bea160a4cc8c0c5f843e98b6ff63675ca75"
ROOT = Path(__file__).resolve().parents[1]
FOLDER = Path("research-data/evidence-notes")
CASES = [
    ("checks-2026-10-22.md", "checks-2026-10-22-ja.md",
     "fae7bb6fac7e5b80f5ddc906fc6e77f1d5370af00de8e48bfcdea6b132751758",
     ("Watch", "Park", "10.1186/s40100-026-00492-9", "10.1007/s44257-026-00094-1",
      "2610.25822", "](checks-2026-10-22-retail-clarifier.md)")),
    ("2026-10-27-harness-findings.md", "2026-10-27-harness-findings-readable.md",
     "08727265faf589b89469d01fd3bf3ba60537d401c0cdc814c5ce617cd4a54e3a",
     ("08:31:24 UTC", "08:31:44 UTC", "17:57:04 UTC", "UCR", "SBM", "PUR",
      "`(0.5, 1.0, 2.0, 3.0)`", "`<= epochs`", "本文は読み直していません")),
]


def initial(name):
    return subprocess.check_output(["git", "show", f"{BASE}:{FOLDER / name}"], cwd=ROOT)


def current(name):
    return (ROOT / FOLDER / name).read_bytes()


def source_urls(data):
    return {u.rstrip(".,;") for u in re.findall(r"https?://[^\s)`]+", data.decode())}


@pytest.mark.parametrize("original, companion, digest, anchors", CASES)
def test_japanese_reading_preserves_original_and_its_sources(original, companion, digest, anchors):
    old, new = current(original), current(companion)
    assert old == initial(original)
    assert sha256(new).hexdigest() == digest
    assert source_urls(old) == source_urls(new)
    text = new.decode()
    assert f"]({original})" in text and all(a in text for a in anchors)


def test_index_links_both_editions_without_modifying_historical_clarification():
    name = "checks-2026-10-22-retail-clarifier.md"
    assert current(name) == initial(name)
    before, after = initial("README.md"), before_oct29_reader_index(current("README.md"))
    assert sha256(after).hexdigest() == "cb305d82c6197d1bdacd74b2c9d49947b3cd4601eb1171b91732c6627b30e70a"
    first, rest = after.split("## 日本語で開ける10月22日と27日の記録\n".encode(), 1)
    inserted, final = rest.split("## 間違えやすい数値の補足\n".encode(), 1)
    assert first + "## 間違えやすい数値の補足\n".encode() + final == before
    for original, companion, *_ in CASES:
        assert f"]({original})" in inserted.decode() and f"]({companion})" in inserted.decode()
