"""The overlap is a comparison of published reports, not a replication claim."""
import json
from pathlib import Path

import pytest
import yaml

from gryphon_author_overview import before_gryphon_author_overview
from music_experiment_overlap import before_overlap, identities, overlap_hash


ROOT = Path(__file__).resolve().parents[1]
SLUGS = ("gryphon-v2-cascade", "sona-yandex-music")
ROWS = json.loads((ROOT / "tests/music_experiment_overlap.json").read_text())


def test_experiment_overlap_changes_only_evidence_and_its_reader_copy():
    paths = {f"papers/{slug}/{name}" for slug in SLUGS for name in ("lab.yaml", "README.md")}
    assert set(ROWS) == paths
    for path in paths:
        data = (ROOT / path).read_bytes()
        prior = before_overlap(ROOT, path, data)
        for algorithm, prior_hash in identities(prior).items():
            assert overlap_hash(ROOT, path, prior_hash, algorithm) == identities(data)[algorithm]
        with pytest.raises(AssertionError):
            before_overlap(ROOT, path, data + b"\n")
        if path.endswith("lab.yaml"):
            overlap_stage = before_gryphon_author_overview(ROOT, path, data)
            old, new = map(yaml.safe_load, (prior, overlap_stage))
            assert old["sections"].pop("evidence") != new["sections"].pop("evidence")
            assert old == new


@pytest.mark.parametrize("slug", SLUGS)
def test_experiment_counts_compare_like_with_like(slug):
    path = f"papers/{slug}"
    for source in ("lab.yaml", "README.md"):
        text = (ROOT / path / source).read_text()
        assert "独立した追試2件として数えません" in text
        for value in ("1.41%", "1.62%", "7.12%", "15.25%", "2.81%", "4.32%"):
            assert value in text
        assert "教師の有無だけの効果ではありません" in text
        assert "https://arxiv.org/html/2608.11015v2#S7.SS5.SSS4" in text
