"""Keep the original record and verify the separate paper and Lab accounts."""

from hashlib import sha256
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
NAME = "BATCH-2026-09-21"
ORIGINAL = ROOT / f"{NAME}.md"
ARTICLE = ROOT / f"{NAME}-readable.md"


def test_rewrite_preserves_the_history_and_original_commands():
    prior = ORIGINAL.read_bytes()
    assert sha256(prior).hexdigest() == "0ff276de254b2a335fbfebc3b49624618e7a62ddfd11be4c49e632f7d046f41a"
    text = ARTICLE.read_text()
    cmds = re.findall(r"`((?:UV_CACHE_DIR=|uv run |git diff)[^`]+)`", prior.decode())
    assert len(cmds) == 6 and all(f"`{cmd}`" in text for cmd in cmds)
    for marker in (f"]({NAME}.md)", "131件", "51ページ", "36の操作状態", "配布ファイル36個"):
        assert marker in text


def test_six_paper_summaries_have_distinct_evidence_and_links():
    text = ARTICLE.read_text()
    cases = [
        ("LIGE-GR", "2609.18148v1", "lige-gr-meta-listwise", ("1.14%", "0.72%", "0.52%", "60〜80%")),
        ("Sona", "2608.11015v2", "sona-yandex-music", ("各群15%", "4.53%", "6.30%", "狭い")),
        ("UVR", "2609.16407v1", "uvr-wolt-trial-reorder", ("5.5%", "0.16%", "6カ国中5カ国")),
        ("PushDualGen", "2608.07989v1", "pushdualgen-kuaishou", ("計15%を等分", "64.46%", "69.94%", "文面だけ")),
        ("SnapLGR", "2607.28895v3", "snaplgr-snapchat", ("毎日まとめて生成", "0.37%", "T5方式")),
        ("SIDScope", "2608.18779v1", "sidscope-diagnostics", ("8つの対応表", "5群", "p値0.083", "A/Bテストを行っていません")),
    ]
    for title, version, slug, facts in cases:
        body = next(part for part in text.split("\n## ") if part.startswith(title))
        assert f"https://arxiv.org/html/{version}" in body
        assert f"https://mixidota2.github.io/paper-lab/papers/{slug}.html" in body
        assert f"https://arxiv.org/pdf/{version}" in (ROOT / "papers" / slug / "lab.yaml").read_text()
        assert all(fact in body for fact in facts)

    lab_section = text.split("## Labの教材で確認した範囲")[1].split("## 当日の公開前検査")[0]
    for marker in ("CPU", "v1.0.1", "12商品", "11種類", "2商品", "1件", "3・6・11種類", "Mechanism PARTIAL", "NOT TESTED"):
        assert marker in lab_section
    assert (ROOT / "papers/sidscope-diagnostics/official-check.json").is_file()
