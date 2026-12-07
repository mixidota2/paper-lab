from pathlib import Path
import subprocess
import sys

from paper_lab.build import build
from paper_result_overviews import before_paper_result_overview

ROOT = Path(__file__).resolve().parents[1]
SLUG = "stockout-data-debt"
REL = f"papers/{SLUG}/README.md"


def test_stockout_debt_readme_separates_assumptions_author_experiment_and_replay(tmp_path):
    raw = (ROOT / REL).read_bytes()
    assert "この教材では" in before_paper_result_overview(ROOT, REL, raw).decode()
    summary, example = raw.decode().split("## 画面で何を比べるか", 1)
    for term in ("0.1225", "0.07248", "30組", "27通り", "9設定", "18設定",
                 "6設定で下がり", "3設定で上がりました", "実店舗で発注方法を変えた効果は測っていません"):
        assert term in summary
    assert "run.py" not in summary
    assert "0.25〜0.75" in example
    assert "配布コードの計算に含めていません" in example
    assert "0.07248" not in example
    build(ROOT, site_dir=tmp_path)
    d = tmp_path / "downloads" / SLUG
    assert (d / "README.md").read_bytes() == raw
    result = d / "results.json"
    expected = result.read_bytes()
    result.unlink()
    subprocess.run([sys.executable, "-S", "run.py"], cwd=d, check=True)
    assert result.read_bytes() == expected
