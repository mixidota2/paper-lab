import json
import subprocess
import sys
from pathlib import Path

from paper_lab.build import build


ROOT = Path(__file__).resolve().parents[1]
SLUG = "otto-gbdt-vs-dnn-ltr"
PAPER = ROOT / "papers" / SLUG


def test_otto_guide_distinguishes_online_test_from_the_toy_ranking(tmp_path):
    raw = (PAPER / "README.md").read_bytes()
    author, example = raw.decode().split("## Labの例では、クリックと注文に置く重みだけを変える")
    assert all(x in author for x in ("上位15件", "8週間", "1.86%", "0.56%", "利益が増えたかは分かりません"))
    assert "0.980009" not in author
    assert "この数字はOTTOのTwo-TowerとLambdaMARTの差や、売上の増減を表しません" in example
    output = tmp_path / "standalone"
    output.mkdir()
    (output / "run.py").write_bytes((PAPER / "run.py").read_bytes())
    subprocess.run([sys.executable, str(output / "run.py")], cwd=output, check=True, timeout=30)
    assert (output / "results.json").read_bytes() == (PAPER / "results.json").read_bytes()
    experiment = json.loads((output / "results.json").read_text())["experiments"][0]
    assert experiment["n"] == {"train_queries": 160, "test_queries": 240, "items_per_query": 8}
    orders = [experiment["metrics"][str(a)]["NDCG_order@3"] for a in (0, 0.5, 1)]
    assert orders == [0.980009, 0.841611, 0.599897]
    site = tmp_path / "site"
    build(ROOT, site_dir=site)
    assert (site / "downloads" / SLUG / "README.md").read_bytes() == raw
    html = (site / "papers" / f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in html
