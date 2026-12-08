"""Verify the authored tutorial separately from the original overview and runner."""
from hashlib import sha256
from pathlib import Path

import pytest
from apollo_method_reader_revision import METHOD, before_apollo_method, apollo_method_hash
from prose_preservation import before_apollopfn_full_prose

ROOT = Path(__file__).resolve().parents[1]


def test_exact_method_transition_retains_both_predecessors():
    raw = (ROOT / METHOD).read_bytes()
    before = before_apollo_method(ROOT, METHOD, raw)
    assert raw != before and before_apollopfn_full_prose(ROOT, METHOD, raw) != before
    assert apollo_method_hash(ROOT, METHOD, sha256(before).hexdigest()) == sha256(raw).hexdigest()
    with pytest.raises(AssertionError):
        before_apollo_method(ROOT, METHOD, raw + b'\n')
    with pytest.raises(AssertionError):
        apollo_method_hash(ROOT, METHOD, sha256(raw).hexdigest())


def test_method_describes_promotion_availability_and_boundaries():
    s = (ROOT / METHOD).read_text()
    assert all(v in s for v in ('SRNGN', '図7', 'AttnFeat', 'AttnSamp', '層正規化', 'RoPE'))
    assert '月曜日の時点で決まっている金曜日の販促' in s
    assert 'その週の販売実績は入力しません' in s
    assert '対象系列でモデルの重みを更新せず' in s
    assert '時系列全体の同時分布を示していません' in s


def test_article_and_download_are_reachable_without_altering_toy_assets(tmp_path):
    from paper_lab.build import build
    assert len(build(root=ROOT, site_dir=tmp_path)) == 123
    assert 'href="papers/apollopfn.html"' in (tmp_path / 'index.html').read_text()
    html = (tmp_path / 'papers/apollopfn.html').read_text()
    for phrase in ('月曜日の時点で決まっている金曜日の販促','その週の販売実績は入力しません','時系列全体の同時分布を示していません'):
        assert phrase in html
    assert 'href="../downloads/apollopfn/README.md"' in html
    downloads = tmp_path / 'downloads/apollopfn'
    assets = ('README.md', 'method.md', 'lab.yaml', 'run.py', 'results.json')
    assert {entry.name for entry in downloads.iterdir()} == set(assets)
    for name in assets:
        assert (tmp_path / 'downloads/apollopfn' / name).read_bytes() == (ROOT / 'papers/apollopfn' / name).read_bytes()
