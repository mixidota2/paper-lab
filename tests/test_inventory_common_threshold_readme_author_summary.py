from pathlib import Path
import subprocess
import sys

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "inventory-common-threshold-history"


def test_download_separates_theorems_from_lab_results(tmp_path):
    raw = (ROOT / "papers" / SLUG / "README.md").read_bytes()
    summary, lab = raw.decode().split("## 配布コードで計算する", 1)
    for term in ("約1.582倍以下", "条件付き確率を正確に", "同じ情報で判断する最適方策",
                 "従来の2倍", "O(T³ log M)", "実店舗での費用削減を測っていません"):
        assert term in summary
    assert "96条件" not in summary and "96条件" in lab
    assert "sys.float_info.min <= epsilon < 0.5" in lab
    build(ROOT, site_dir=tmp_path)
    files = tmp_path / "downloads" / SLUG
    assert (files / "README.md").read_bytes() == raw
    result = files / "results.json"
    expected = result.read_bytes()
    result.unlink()
    subprocess.run([sys.executable, "-S", "run.py"], cwd=files, check=True)
    assert result.read_bytes() == expected
