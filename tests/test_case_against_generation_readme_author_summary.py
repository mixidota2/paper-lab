from pathlib import Path

from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
SLUG = "case-against-generation-retrieval"


def test_download_places_author_evidence_before_artificial_example(tmp_path):
    raw = (ROOT / "papers" / SLUG / "README.md").read_bytes()
    summary, lab = raw.decode().split("## 人工データで", 1)
    for token in ("定期的に更新して保存", "4.3〜35.3%", "0.0471から0.0380",
                  "既存モデルの0.5%", "利用者のクリック率が改善したことも示しません"):
        assert token in summary
    assert "16件" not in summary and "16件" in lab
    assert "各枝は、そこに入った候補の平均点で並べます" in lab
    assert "共通コードを含むリポジトリを取得" in lab
    build(ROOT, site_dir=tmp_path)
    assert (tmp_path / "downloads" / SLUG / "README.md").read_bytes() == raw
