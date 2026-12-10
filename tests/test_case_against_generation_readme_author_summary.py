from pathlib import Path

import yaml

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "case-against-generation-retrieval"


def test_download_places_author_evidence_before_artificial_example(tmp_path):
    raw = (ROOT / "papers" / SLUG / "README.md").read_bytes()
    summary, lab = raw.decode().split("## 人工データで", 1)
    source = yaml.safe_load((ROOT / "papers" / SLUG / "lab.yaml").read_text())
    overview = summary.split("## 論文の概要\n\n", 1)[1].split("\n\n出典：", 1)[0]
    assert overview == source["sections"]["overview"]
    for token in ("定期的に更新して保存", "4.3〜35.3%", "0.0471から0.0380",
                  "既存モデルの0.5%", "予測損失", "利用者のクリック率が改善したことや"):
        assert token in summary
    assert "16件" not in summary and "16件" in lab
    assert "各枝は、そこに入った候補の平均点で並べます" in lab
    assert "共通コードを含むリポジトリを取得" in lab
    build(ROOT, site_dir=tmp_path)
    article = (tmp_path / "papers" / f"{SLUG}.html").read_text()
    public_overview = article.split('id="overview"', 1)[1].split('</section>', 1)[0]
    assert "既存モデルの0.5%" in public_overview and "予測損失" in public_overview
    assert "16件" not in public_overview
    assert "4.3〜35.3%" in (tmp_path / "index.html").read_text()
    assert (tmp_path / "downloads" / SLUG / "README.md").read_bytes() == raw
