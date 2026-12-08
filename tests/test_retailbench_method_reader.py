from pathlib import Path

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "retailbench-long-horizon-store-agents"


def test_published_method_distinguishes_simulator_from_two_cash_policies(tmp_path):
    raw = (ROOT / "papers" / SLUG / "method.md").read_bytes()
    paper, toy = raw.decode().split("## Labの人工例", 1)
    assert "Oracle Policy" in paper and "同じ情報だけを使う比較ではありません" in paper
    for token in ("p*(1-r)-c", "q_t=min(需要,floor(max(日初現金,0)/原価))",
                  "翌日以降は取引も家賃も0", "10日連続", "−70.5",
                  "0.29999999999999993なら2個", "9,007,199,254,740,991", "旧schema 1"):
        assert token in toy
    build(ROOT, site_dir=tmp_path)
    assert (tmp_path / "downloads" / SLUG / "method.md").read_bytes() == raw
    published = (tmp_path / "papers" / f"{SLUG}.html").read_text()
    assert "Labの人工例では、同じ需要のもとで仕入先だけを変える" in published
