from pathlib import Path
import subprocess
import sys

from paper_lab.build import build
from paper_result_overviews import before_paper_result_overview

ROOT = Path(__file__).resolve().parents[1]
SLUG = "stockout-label-policy-sales"
REL = f"papers/{SLUG}/README.md"


def test_stockout_download_distinguishes_paper_nwis_and_lab_wis(tmp_path):
    raw = (ROOT / REL).read_bytes()
    assert "Labでは架空の販売記録を使い" in before_paper_result_overview(ROOT, REL, raw).decode()
    summary, example = raw.decode().split("## Labの計算を実行する", 1)
    for term in ("2,385系列", "0.6838", "0.6676", "0.6778", "0.6792", "0.7010", "0.7107",
                 "0.6499", "20日分", "売上金額でも", "欠品で買えなかった分は含みません"):
        assert term in summary
        assert term not in example
    assert "正規化済みの販売値" in summary
    assert "Labの値を論文のnWISと直接比べることはできません" in example
    for term in ("2.6143", "0.2286", "1.5429", "7.0857", "論文のnWISと直接比べることはできません"):
        assert term in example
        assert term not in summary
    build(ROOT, site_dir=tmp_path)
    download = tmp_path / "downloads" / SLUG
    assert (download / "README.md").read_bytes() == raw
    result = download / "results.json"
    expected = result.read_bytes()
    result.unlink()
    subprocess.run([sys.executable, "run.py"], cwd=download, check=True)
    assert result.read_bytes() == expected
