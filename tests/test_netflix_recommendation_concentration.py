import json
import re
from pathlib import Path
import runpy

import pytest
import yaml


PAPER = Path(__file__).resolve().parents[1] / "papers/netflix-recommendation-concentration"
FIXTURE = runpy.run_path(str(PAPER / "run.py"))


def test_reading_paths_cover_all_assigned_accounts_and_match_page():
    result = FIXTURE["evaluate"]()
    assert result == json.loads((PAPER / "results.json").read_text())
    assert result["fixture"] == "synthetic"
    for arm in ("control", "treatment"):
        assert result[arm]["assigned"] == sum(result[arm]["paths"].values()) == 1000
        assert result[arm]["readers"] == 100
    assert result["difference_accounts"] == {
        "changed_row": 15, "other_rows": -8, "search": -7, "no_progress": 0,
        "all_readers": 0,
    }
    assert result["difference_percentage_points"] == {
        "changed_row": 1.5, "other_rows": -0.8, "search": -0.7,
        "no_progress": 0.0, "all_readers": 0.0,
    }
    sections = yaml.safe_load((PAPER / "lab.yaml").read_text())["sections"]
    numbers = [tuple(map(int, row)) for row in re.findall(
        r"<td>(\d+)</td><td>(\d+)</td></tr>", sections["executable_understanding"]
    )]
    assert numbers == [(20, 35), (35, 27), (45, 38), (900, 900), (100, 100)]


@pytest.mark.parametrize("counts", [(20, 35, 45, 901), (-1, 0, 0, 1001), (1000,)])
def test_rejects_inconsistent_counts(counts):
    with pytest.raises(ValueError):
        FIXTURE["summarize"](counts, 1000)
