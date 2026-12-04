from pathlib import Path
import hashlib
import re

from reader_index_revision import before_oct20_stockout_section, before_oct23_prophet_section, before_oct19_forecast_section, before_oct26_inventory_entry, before_wrapped_s2_entry


NOTES = Path(__file__).resolve().parents[1] / "research-data" / "evidence-notes"


def test_archived_source_stays_unchanged():
    old = NOTES / "checks-2026-10-23.md"
    assert hashlib.sha256(old.read_bytes()).hexdigest() == "144b28be430ba86024e6f99b787bc9b5eac569636357901999a1bf542718b191"


def test_readable_version_separates_the_historical_audit_from_the_revision():
    new = (NOTES / "checks-2026-10-23-readable.md").read_text()
    for marker in (
        "3〜70週", "41〜70週", "71〜100週", "N-BEATSx", "19水準",
        "補足のEC.4.2節", "0.647から0.713", "0.499から0.505",
        "Alibabaでの比較は、この指摘の対象外",
    ):
        assert marker in new
    assert (NOTES / "README.md").read_text().count("(checks-2026-10-23-readable.md)") == 1
    for destination in re.findall(r"\]\(([^)]+)\)", new):
        if not destination.startswith("https://"):
            assert (NOTES / destination).is_file()


def test_historical_index_is_unchanged_except_for_the_reviewed_section():
    before = before_oct23_prophet_section(before_oct20_stockout_section(before_oct19_forecast_section(before_oct26_inventory_entry(before_wrapped_s2_entry((NOTES / "README.md").read_bytes())))))
    assert hashlib.sha256(before).hexdigest() == (
        "a24f3f947751e0b5231cb421756d18136a83ed587f41634ea85f8590e9df9f35"
    )
