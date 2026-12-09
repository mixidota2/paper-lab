import re
from pathlib import Path

import pytest
import yaml

from paper_result_overviews import before_reader_summary, ids, records

ROOT = Path(__file__).resolve().parents[1]
PAPER = "papers/evaluation-choices-forecasting-leaderboard"


def test_overview_reports_three_author_comparisons_consistently():
    lab = yaml.safe_load((ROOT / PAPER / "lab.yaml").read_text())
    readme = (ROOT / PAPER / "README.md").read_text()
    text = lab["sections"]["overview"]
    assert text == re.search(r"^## 概要\n\n([\s\S]*?)\n\n## ", readme, re.M)[1]
    data, units, intervals, choices = text.split("\n\n")
    assert all(x in data for x in ("67か月", "1,887社", "少なくとも一つの予測時点"))
    assert all(x in units for x in ("19手法", "625組", "WAPE", "2位", "16位", "M5", "7位"))
    assert "23位" not in units and "17位" not in units
    assert all(x in intervals for x in ("順位の相関は0.02", "同じ手順で区間", "直接出す予測区間の比較ではありません"))
    assert all(x in choices for x in ("上位3つ", "5,832件", "0.946", "0.724", "0.540", "差の54.6%", "54%を埋め", "発注や在庫の費用"))
    assert "Lab" not in text
    assert "表1" in readme and "25手法中23位" in readme and "買い手別17位" in readme


@pytest.mark.parametrize("name", ["lab.yaml", "README.md"])
def test_rewrite_only_touches_exact_author_overview(name):
    path = f"{PAPER}/{name}"
    live = (ROOT / path).read_bytes()
    preceding = before_reader_summary(ROOT, path, live)
    record = records(ROOT)[path]
    assert ids(preceding) == record["after"]
    change, = record["reader_followup"]["changes"]
    assert live.replace(change["new"].encode(), change["old"].encode(), 1) == preceding
    with pytest.raises(AssertionError):
        before_reader_summary(ROOT, path, live + b"\n")
