from hashlib import sha256
from pathlib import Path

from reader_index_revision import before_oct20_stockout_section, before_oct19_forecast_section, before_oct26_inventory_entry, before_wrapped_s2_entry


NOTES = Path(__file__).resolve().parents[1] / "research-data" / "evidence-notes"


def test_original_and_prior_reading_index_are_preserved():
    assert sha256((NOTES / "checks-2026-10-20.md").read_bytes()).hexdigest() == "8dc567e1b56ce3830ae44d7cfab464fc568b588d1be7404ff689c34706a50bdb"
    prior = before_oct20_stockout_section(before_oct19_forecast_section(before_oct26_inventory_entry(before_wrapped_s2_entry((NOTES / "README.md").read_bytes()))))
    assert sha256(prior).hexdigest() == "2d0c5d4915418fd1c26ddea9b862b39ee36c7f9d17d2ab7cf280f62e7194dbea"


def test_theorem_conditions_and_artificial_data_are_explicit():
    text = (NOTES / "checks-2026-10-20-readable.md").read_text()
    anchors = ("https://arxiv.org/html/2610.17465v1", "定理4.5", "係数の大きさに上限があることが前提",
               "M5には在庫量や欠品フラグがありません", "合成データだけで行った別の実験では、この項を使っていません",
               "(checks-2026-10-20.md)")
    assert all(anchor in text for anchor in anchors)
