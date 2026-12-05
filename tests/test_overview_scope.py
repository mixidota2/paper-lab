"""Guard the paper-summary boundary; this is not a check of scientific accuracy."""

from pathlib import Path
import re

import pytest

from paper_lab.models import load_all_labs

ROOT = Path(__file__).resolve().parents[1]
INTRODUCES_LAB = re.compile(
    r"(?:^|[。！？]\s*)\s*(?:\*\*)?"
    r"(?:この教材(?:は|で|の)|教材では|この\s*Lab(?:は|で|の)|Lab\s*(?:では|が作った))",
    re.MULTILINE,
)
CONTROLS = re.compile(
    r"(?:スライダーを(?:動かすと|操作すると)|ボタンを押してください|画面で条件を切り替えられます)"
)
VISUAL_FIELDS = ("figures", "teaching_figures", "interactives")


def scope_violations(text, visuals):
    issues = []
    if not text.strip():
        issues.append("missing paper summary")
    if INTRODUCES_LAB.search(text) or CONTROLS.search(text):
        issues.append("Lab exercise description or instructions")
    for item in visuals:
        if item.get("after") == "overview":
            issues.append("visual belongs after a separate section")
    return issues


@pytest.mark.parametrize("summary,visuals,expected", [
    ("", [], ["missing paper summary"]),
    ("著者は商品コードの生成を調べました。教材では、固定する範囲を試せます。",
     [], ["Lab exercise description or instructions"]),
    ("同じ系列の過去で学習し未来を評価しました。この教材は独自の合成例です。",
     [], ["Lab exercise description or instructions"]),
    ("著者は既存法と比べました。スライダーを動かすと結果が変わります。",
     [], ["Lab exercise description or instructions"]),
    ("著者は2つの方式を比べました。", [{"after": "overview"}],
     ["visual belongs after a separate section"]),
    ("著者は人工データを使い、比較対象5件の平均より誤差が小さいと報告しました。",
     [{"after": "executable_understanding"}], []),
    ("著者の教材では、12条件を比べました。", [], []),
    ("著者は、ボタンを押した人数を測りました。", [], []),
])
def test_scope_flags_old_mistakes_but_allows_author_experiments(summary, visuals, expected):
    assert scope_violations(summary, visuals) == expected


def test_every_article_keeps_its_overview_separate_from_lab_exercises():
    labs = load_all_labs(ROOT / "papers")
    assert labs
    failures = {}
    for lab in labs:
        visuals = [visual for field in VISUAL_FIELDS for visual in getattr(lab, field)]
        issues = scope_violations(lab.sections.get("overview", ""), visuals)
        if issues:
            failures[lab.id] = issues
    assert not failures, failures
