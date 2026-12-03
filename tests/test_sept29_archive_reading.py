"""Check the historical record without treating the rewrite as a rerun."""

from hashlib import sha256
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
STEM = "BATCH-2026-09-29"
ORIGINAL = ROOT / f"{STEM}.md"
READABLE = ROOT / f"{STEM}-readable.md"


def test_original_and_exact_historic_commands_are_preserved():
    assert sha256(ORIGINAL.read_bytes()).hexdigest() == (
        "c296ef941d0aa0cfc527977e51cfa932ced72dcb2398c707b9fe2287b894c588"
    )
    commands = re.findall(r"`(UV_CACHE_DIR=[^`]+|uv run python skills/[^`]+)`", ORIGINAL.read_text())
    assert len(commands) == 5
    text = READABLE.read_text()
    assert all(f"`{command}`" in text for command in commands)
    for marker in (f"]({STEM}.md)", "82ページ", "191件", "40の操作状態", "当時の検査を再実行"):
        assert marker in text


def test_all_papers_and_labs_have_separate_outcomes_and_matching_versions():
    text = READABLE.read_text()
    for section, paper, lab, markers in (
        ("SabreAgent", "2609.19760v2", "sabreagent-design-time-inventory",
         ("1,320事例", "0.6311", "0.5380", "0.6180", "0.0138", "架空", "再実行")),
        ("OR-Transformer", "2609.01933v2", "or-transformer-joint-replenishment",
         ("1,024商品", "128経路", "50回", "約35万", "約139万", "学習させていません")),
        ("Switch-Hurdle", "2602.22685v1", "switch-hurdle-intermittent-demand",
         ("0.6307", "0.6403", "53.99%", "55.60%", "追試していません")),
    ):
        row = next(part for part in text.split("\n## ") if part.startswith(section))
        assert f"https://arxiv.org/html/{paper}" in row
        assert f"https://mixidota2.github.io/paper-lab/papers/{lab}.html" in row
        assert f"https://arxiv.org/pdf/{paper}" in (ROOT / "papers" / lab / "lab.yaml").read_text()
        assert "著者ら" in row and "[Labの" in row
        assert all(marker in row for marker in markers)
    assert "Mechanism PARTIAL" in text and "Production applicabilityはNOT TESTED" in text
