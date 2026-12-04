from hashlib import sha256
from pathlib import Path

from reader_index_revision import before_wrapped_s2_entry


NOTES = Path(__file__).resolve().parents[1] / "research-data" / "evidence-notes"


def test_preserve_the_historical_note_and_index():
    assert sha256((NOTES / "wrapped-s2-review-2026-10-23.md").read_bytes()).hexdigest() == "98da79ee983df346426360a8443b687bea05c243885c0920915f9eff148046b7"
    before = before_wrapped_s2_entry((NOTES / "README.md").read_bytes())
    assert sha256(before).hexdigest() == "238263a599ab38bf12bf4456a53b107d92173d94c6935fae967ad3e814958541"


def test_store_sales_and_household_purchasing_are_distinct():
    text = (NOTES / "wrapped-s2-review-2026-10-23-readable.md").read_text()
    for marker in ("分割時系列分析", "デルタ法", "ロジスティック回帰", "女性ごとのランダム効果", "3.3ポイント",
                   "95%信頼区間は−2.5〜+9.2ポイント", "差を直接表しません", "店舗の割付は無作為ではなく",
                   "https://doi.org/10.1371/journal.pmed.1004575.s006", "(wrapped-s2-review-2026-10-23.md)"):
        assert marker in text
