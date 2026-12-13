import json
from pathlib import Path

from paper_lab.build import build


ROOT = Path(__file__).resolve().parents[1]
SLUG = "whole-foods-shelf"
PAPER = ROOT / "papers" / SLUG


def test_wholefoods_download_guide_distinguishes_simulation_and_example(tmp_path):
    raw = (PAPER / "README.md").read_bytes()
    author, example = raw.decode().split("## Labの例では、二つの部門への配り方を81通り試す")
    assert all(text in author for text in ("改装案で7.5%", "新店案で6.7%", "売場を変えた後に測った売上は載っていません", "対象店舗数"))
    assert "269.0716" not in author
    assert "この点数は売上金額ではありません" in example
    assert "配布した `run.py` だけでは動きません" in example
    result = json.loads((PAPER / "results.json").read_text())["explorer"]
    for beta, pair in ((0.0, (10, 90)), (0.5, (55, 45)), (1.0, (90, 10))):
        frame = next(f for f in result["frames"] if f["value"] == beta)
        scores = [(n, 20 * n ** beta + 18 * (100 - n) ** 0.5) for n in range(10, 91)]
        opt, best = max(scores, key=lambda p: p[1])
        assert (opt, 100 - opt) == pair
        assert len(frame["lines"][0]["values"]) == len(scores) == 81
        assert [bar["value"] for bar in frame["bars"]] == [round(scores[40][1], 4), round(best, 4)]
    build(ROOT, site_dir=tmp_path)
    assert (tmp_path / "downloads" / SLUG / "README.md").read_bytes() == raw
    html = (tmp_path / "papers" / f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in html
