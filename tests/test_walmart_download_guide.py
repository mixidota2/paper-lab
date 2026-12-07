import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest


BASE = Path(__file__).resolve().parents[1] / "papers/walmart-demand-transfer"


def test_download_guide_separates_author_study_and_reproducible_example(tmp_path):
    text = (BASE / "README.md").read_text()
    evidence, experiment = text.split("## 人工データで確かめられること", 1)
    for marker in ("50カテゴリ", "5地点", "4地点", "0.18から0.07", "0.02から0.03",
                   "実店舗で測った結果ではありません"):
        assert marker in evidence
    for marker in ("60個分をB", "20個分をC", "残り20個分", "python3 run.py", "results.json"):
        assert marker in experiment
    shutil.copyfile(BASE / "run.py", tmp_path / "run.py")
    subprocess.run([sys.executable, "-I", "run.py"], cwd=tmp_path, check=True)
    output = json.loads((tmp_path / "results.json").read_text())
    assert output["adjusted"] == [0, 120.0, 60.0, 30.0]
    unittest.TestCase().assertAlmostEqual(output["lost_demand"], 20.0)
