from pathlib import Path

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "trace-verifier-brittleness"


def test_trace_download_leads_with_author_studies_not_illustration(tmp_path):
    raw = (ROOT / "papers" / SLUG / "README.md").read_bytes()
    summary, toy = raw.decode().split("## Labの在庫の例を実行する", 1)
    for word in ("25件の人工課題", "0.250", "差はなくなりました", "0.130", "15〜36%"):
        assert word in summary
    assert "在庫を8から5" not in summary
    assert "在庫を8から5" in toy and "12条件" in toy
    build(ROOT, site_dir=tmp_path)
    assert (tmp_path / "downloads" / SLUG / "README.md").read_bytes() == raw
