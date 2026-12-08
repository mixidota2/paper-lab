import json
from fractions import Fraction
from pathlib import Path

from paper_lab.build import build


ROOT = Path(__file__).resolve().parents[1]
SLUG = "contextual-deconvolution"
PAPER = ROOT / "papers" / SLUG


def test_contextual_download_guide_keeps_paper_and_example_separate(tmp_path):
    raw = (PAPER / "README.md").read_bytes()
    author, example = raw.decode().split("## Labの例では、同じ8期の需要に二つの在庫を当てはめる")
    assert all(text in author for text in ("4.82ドル", "4.01ドル", "8.93ドル", "9.56ドル", "17〜25%", "1,000商品", "100商品"))
    assert "8/9" not in author
    assert "論文の約0.20を再現した値ではありません" in example
    assert "配布した `run.py` だけでは動きません" in example

    result = json.loads((PAPER / "results.json").read_text())["explorer"]
    frame = result["frames"][result["default"]]
    assert frame["value"] == 0.20
    demand, varied, constant = (line["values"] for line in frame["lines"])

    def units(plan):
        return (
            sum(max(s - d, 0) for s, d in zip(plan, demand, strict=True)),
            sum(max(d - s, 0) for s, d in zip(plan, demand, strict=True)),
        )

    excess_varied, short_varied = units(varied)
    excess_constant, short_constant = units(constant)
    assert (excess_varied, short_varied, excess_constant, short_constant) == (48, 4, 12, 36)
    assert Fraction(short_constant - short_varied, excess_varied - excess_constant) == Fraction(8, 9)
    assert [bar["value"] for bar in frame["bars"]] == [13.6, 38.4]
    build(ROOT, site_dir=tmp_path)
    assert (tmp_path / "downloads" / SLUG / "README.md").read_bytes() == raw
    html = (tmp_path / "papers" / f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in html
