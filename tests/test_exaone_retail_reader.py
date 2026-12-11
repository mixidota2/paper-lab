from pathlib import Path

import pytest
import yaml

from exaone_retail_reader import PATHS, before_exaone_retail_reader

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / 'papers/exaone-demand-routed-tsfm'


def test_download_and_web_start_with_the_same_author_summary():
    article = (PAPER / 'README.md').read_text()
    sections = yaml.safe_load((PAPER / 'lab.yaml').read_text())['sections']
    overview = article.split('## 論文の概要\n\n', 1)[1].split('\n\n[原論文の評価方法と結果]', 1)[0]
    assert sections['overview'] == overview
    assert 'Lab' not in overview
    assert '22のデータセット' in overview and '時間別の電力' in overview
    assert '10.70' in overview and '10.63' in overview and '同等と解釈' in overview
    assert '実店舗で発注を変えた場合の欠品や在庫費用も測っていません' in overview
    for val in ('0.746', '0.768', '0.719', '0.747', '1.010', '0.912'):
        assert val in article and val in sections['evidence']


def test_article_revision_reverses_only_exact_expected_bytes():
    for path in PATHS:
        raw = (ROOT / path).read_bytes()
        assert before_exaone_retail_reader(ROOT, path, raw) != raw
        with pytest.raises(AssertionError):
            before_exaone_retail_reader(ROOT, path, raw + b'\n')
