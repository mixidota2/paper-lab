from hashlib import sha256
from pathlib import Path
import re

from reader_index_revision import before_oct19_forecast_section, before_oct26_inventory_entry, before_wrapped_s2_entry


NOTES = Path(__file__).resolve().parents[1] / "research-data" / "evidence-notes"


def test_original_and_preexisting_reader_index_bytes_are_kept():
    assert sha256((NOTES / "checks-2026-10-19.md").read_bytes()).hexdigest() == "c9b0d3f0864c4e377d050d7d2ca0f9b53dbb8979898ce687fe0f5a712a55227c"
    before = before_oct19_forecast_section(before_oct26_inventory_entry(before_wrapped_s2_entry((NOTES / "README.md").read_bytes())))
    assert sha256(before).hexdigest() == "e821608029271249977811a408e5748bfb985e7f8d686b15ea876655e7260d92"


def test_paper_list_and_public_weight_are_separate():
    text = (NOTES / "checks-2026-10-19-readable.md").read_text()
    assert len(re.findall(r"https://arxiv.org/abs/\d+\.\d+", text)) == 6
    for marker in ("投稿履歴", "当時", "1.0742", "1.0667", "未公開の重み", "非商用", "(checks-2026-10-19.md)"):
        assert marker in text
