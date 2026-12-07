"""Protect original and current downloads while leaving author and toy data unchanged."""
from pathlib import Path
from hashlib import sha256

import yaml

from paper_result_overviews import before_paper_result_overview

import pytest
from switch_reader_download_revision import PATHS, before_switch_reader_download, switch_reader_download_hash

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('path', sorted(PATHS))
def test_exact_reader_download_transition(path):
    current = before_paper_result_overview(ROOT, path, (ROOT / path).read_bytes())
    before = before_switch_reader_download(ROOT, path, current)
    assert before != current
    assert switch_reader_download_hash(ROOT, path, sha256(before).hexdigest()) == sha256(current).hexdigest()
    with pytest.raises(AssertionError):
        switch_reader_download_hash(ROOT, path, sha256(current).hexdigest())
    with pytest.raises(AssertionError):
        before_switch_reader_download(ROOT, path, current + b'\n')


def test_downloads_distinguish_actual_results_and_the_teaching_example():
    base = ROOT / 'papers/switch-hurdle-intermittent-demand'
    readme = (base / 'README.md').read_text()
    method = (base / 'method.md').read_text()
    mapping = (base / 'mapping.md').read_text()
    assert all(v in readme for v in ('0.6307', '0.6403', 'PatchTST', 'MASEが小さいのはTFT', '0.27個',
                                     '2.40個', '3.2個', '結果](results.json)',
                                     '各日の入力を、学習で選んだ一つの処理ネットワークに渡します',
                                     '売れる確率と数量の分布を別々に出します', '負の二項分布から0個を除いて'))
    overview = yaml.safe_load((base / 'lab.yaml').read_text())['sections']['overview']
    assert readme.split('## 論文の概要\n\n', 1)[1].startswith(overview + '\n\n')
    assert '平均絶対誤差を重視して学習した別の比較' in overview
    assert 'TFTが0.8983、Switch-Hurdleが0.8992' in overview
    assert 'TFTは0.5803、Switch-Hurdleは0.5865' in overview
    assert '実際に売れた個数の合計で割った値（WAPE）' in overview
    assert '著者のモデルを学習させる教材ではありません' in readme
    assert '学習時は前の日の実績も使い' in method and '予測時のデコーダー' in method
    assert '1個以上の各数量の確率を 1−p₀ で割ると、合計は1に戻ります' in method
    assert 'さらに p⁺ を掛ける' in method
    assert '各割合の分母は、その数量区分に入った入力数' in mapping
    assert '公開コードが存在しないと判断したわけではありません' in mapping


def test_downloads_reachable_on_rendered_site(tmp_path):
    from paper_lab.build import build
    slug = 'switch-hurdle-intermittent-demand'
    assert len(build(root=ROOT, site_dir=tmp_path)) == 123
    assert f'href="papers/{slug}.html"' in (tmp_path / 'index.html').read_text()
    article = (tmp_path / 'papers' / f'{slug}.html').read_text()
    for phrase in ('0.6307','0.6403','1個以上の各数量の確率','各割合の分母は、その数量区分に入った入力数'):
        assert phrase in article
    for name in ('README.md','method.md','mapping.md','lab.yaml','run.py','results.json'):
        assert (tmp_path / 'downloads' / slug / name).read_bytes() == (ROOT / 'papers' / slug / name).read_bytes()
