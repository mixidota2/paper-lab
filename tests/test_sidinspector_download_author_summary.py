from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "sidinspector-mapping-diagnostics"


def test_download_separates_author_mapping_comparison_from_six_item_example(tmp_path):
    source = ROOT / "papers" / SLUG / "README.md"
    summary, lab = source.read_text().split("## 人工例を実行する", 1)
    for token in ("23,742商品", "97.7%", "0.154", "0.447", "公式GRIDの学習手順全体", "表2からは分かりません"):
        assert token in summary
    assert "架空の6商品" not in summary and "架空の6商品" in lab
    build(ROOT, site_dir=tmp_path)
    published = tmp_path / "downloads" / SLUG
    assert (published / "README.md").read_bytes() == source.read_bytes()
    results = published / "results.json"
    expected = results.read_bytes()
    results.unlink()
    subprocess.run([sys.executable, "-S", "run.py"], cwd=published, check=True)
    assert results.read_bytes() == expected
