from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "hasterad-retail-substitution"
PAPER = ROOT / "papers" / SLUG


def test_hasterad_download_explains_author_versus_lab(tmp_path):
    readme = (PAPER / "README.md").read_text()
    summary = readme.split("## 論文の概要\n\n", 1)[1].split("## Labの人工例", 1)[0]
    for key in ("54店舗", "195商品", "100回", "9.8%", "17.8%", "10.9%", "16.5%", "99.6%",
                "実際の買い替え先は確認できません", "実店舗で品ぞろえを変えて利益を測った結果ではありません"):
        assert key in summary
    assert "run.py" not in summary and "A1とA2" not in summary
    assert "## Labの人工例" in readme and "## Labで分かったことと分からないこと" in readme
    build(ROOT, site_dir=tmp_path)
    download = tmp_path / "downloads" / SLUG
    assert (download / "README.md").read_text() == readme
    result = download / "results.json"
    expected = result.read_bytes()
    result.unlink()
    subprocess.run([sys.executable, "run.py"], cwd=download, check=True)
    assert result.read_bytes() == expected
