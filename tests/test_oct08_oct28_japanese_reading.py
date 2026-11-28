"""Verify historical originals and the scope of the two Japanese reading copies."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess

import pytest

BASE = "4b9fe2d7449bf45e39fbad24d64b1d2b8a24aca1"
ROOT = Path(__file__).resolve().parents[1]
FOLDER = Path("research-data/evidence-notes")
FILES = {
    "daily-2026-10-08": (
        "ea8265eb3987df8877e0c6cb8b83ac010839ee789d4348b6828ce9e1a8305274", 2, 4),
    "checks-2026-10-28": (
        "089775723dbe115e8d88d0121a4db9e04cede7949f82f0405fb06e057486bd5b", 16, 0),
}

def urls(data):
    return {u.rstrip(".,;") for u in re.findall(r"https?://[^\s)]+", data)}

@pytest.mark.parametrize("name", FILES)
def test_october_note_is_new_while_preserving_source_links_and_dated_original(name):
    digest, source_count, followup_count = FILES[name]
    rel = FOLDER / f"{name}.md"
    old = subprocess.check_output(["git", "show", f"{BASE}:{rel}"], cwd=ROOT)
    assert (ROOT / rel).read_bytes() == old
    revised = (ROOT / FOLDER / f"{name}-ja.md").read_bytes()
    assert sha256(revised).hexdigest() == digest
    original_urls = urls(old.decode())
    revised_urls = urls(revised.decode())
    assert len(original_urls) == source_count and original_urls <= revised_urls
    followups = revised_urls - original_urls
    assert len(followups) == followup_count
    assert all(link.startswith("https://mixidota2.github.io/paper-lab/papers/") for link in followups)
    assert f"]({name}.md)" in revised.decode()
