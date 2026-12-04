"""Keep dated originals byte-stable and distinguish translated notes from new evidence."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = Path("research-data/evidence-notes")
BASE = "56b6dc95e9e4d5d82918b6109a8300be9b3a6def"
NAMES = ("2026-10-26-harness-rec-findings", "checks-2026-10-26")

MARKERS = {
    NAMES[0]: ("17:57:04 UTC", "15:43:50 UTC", "15:03:20 UTC", "14:08:48 UTC",
               "84.8%", "30.5%", "68.4%", "58.4%", "1.843", "1.219", "7.03%",
               "2.655", "2.090", "28.0%", "(1/N) Σ_i m_i/(c_i+1)",
               "(1/N) Σ_i (1/q_i) Σ_j p_ij", "2610.11678", "TRACE+17",
               "300組", "6分野", "25課題", "3つの乱数シード", "コードへのリンクを見つけられませんでした"),
    NAMES[1]: ("+6.3%", "+2.24%", "+3.61%", "+0.9%", "10.56%", "+9.86%",
               "全40ページ", "29ページの図7", "§C・D", "介入3店、対照2店", "PLOS0361063",
               "24ec971dfcf96371a3afaf75ecfdda45418bdb9ba0c97346793770744151e362"),
}

def sources(text):
    urls = re.findall(r"https?://[^\s)]+", text)
    return Counter(x.rstrip(".,;") for x in urls)

@pytest.mark.parametrize("name", NAMES)
def test_translated_note_keeps_source_links_values_and_original(name):
    path = FOLDER / f"{name}.md"
    previous = subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)
    assert (ROOT / path).read_bytes() == previous
    translated = (ROOT / FOLDER / f"{name}-ja.md").read_text()
    assert sources(translated) == sources(previous.decode())
    assert all(value in translated for value in MARKERS[name])
    assert f"[当時の記録]({name}.md)" in translated
    assert "一次資料を読み直したり、実験を再現したりしたわけではありません" in translated

def test_reader_index_links_to_originals_known_translation_and_separate_correction():
    doc = ROOT / FOLDER / "README.md"
    links = set(re.findall(r"\]\(([^()]+)\)", doc.read_text()))
    clarifier = "checks-2026-10-22-retail-clarifier.md"
    assert set(links) == {f"{n}{suffix}.md" for n in NAMES for suffix in ("", "-ja")} | {
        "checks-2026-10-22.md", clarifier, "../README.md",
        "checks-2026-10-22-ja.md", "2026-10-27-harness-findings.md", "2026-10-27-harness-findings-readable.md",
        "daily-2026-10-08.md", "daily-2026-10-08-ja.md", "checks-2026-10-28.md", "checks-2026-10-28-ja.md",
        "checks-2026-10-29.md", "checks-2026-10-29-readable.md",
        "2026-10-26-fresh-rec-detail.md", "2026-10-26-fresh-rec-detail-readable.md",
        "checks-2026-10-23.md", "checks-2026-10-23-readable.md",
        "checks-2026-10-20.md", "checks-2026-10-20-readable.md",
        "checks-2026-10-19.md", "checks-2026-10-19-readable.md",
        "2026-10-26-inventory-findings.md", "2026-10-26-inventory-findings-readable.md",
        "wrapped-s2-review-2026-10-23.md", "wrapped-s2-review-2026-10-23-readable.md",
    }
    assert all((doc.parent / p).is_file() for p in links)
    previous = subprocess.check_output(["git", "show", f"{BASE}:{FOLDER}/checks-2026-10-22.md"], cwd=ROOT)
    assert (doc.parent / "checks-2026-10-22.md").read_bytes() == previous
    note = (doc.parent / clarifier).read_bytes()
    assert sha256(note).hexdigest() == "ea0114c079faa44f81b03893620f57ea022f4ec3ca288e4c819f039661125c9d"
    assert all(marker in note.decode() for marker in ("対象の11カテゴリ", "4.33%", "4.83%", "0.50ポイント", "11.5%", "Alexander"))
