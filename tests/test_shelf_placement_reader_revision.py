from pathlib import Path
import subprocess

import pytest
import yaml

from paper_result_overviews import SHELF_READER_PATHS, before_shelf_reader_revision

ROOT = Path(__file__).resolve().parents[1]
BASE = '1f827cbaf2966c47205e0e498fcdd790bf6c0db6'
PAPER = ROOT / 'papers/shelf-placement-options'


@pytest.mark.parametrize('path', sorted(SHELF_READER_PATHS))
def test_only_reviewed_prose_restores_exact_baseline(path):
    current = (ROOT / path).read_bytes()
    previous = subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT)
    assert before_shelf_reader_revision(ROOT, path, current) == previous
    with pytest.raises(AssertionError):
        before_shelf_reader_revision(ROOT, path, current + b'\n')


def test_overview_and_download_name_the_two_distinct_comparisons():
    sections = yaml.safe_load((PAPER / 'lab.yaml').read_bytes())['sections']
    overview = sections['overview']
    readme = (PAPER / 'README.md').read_text()
    assert readme.split('## 論文の概要\n\n', 1)[1].split('\n## Labで比べる二つの例', 1)[0].strip() == overview
    question, case, comparison = overview.split('\n\n')
    assert 'フックで吊るすか棚板に置くか' in question
    assert '手に取るための隙間' in question
    assert '企業の既存の棚割りより平均4.0%' in case
    assert '5店舗分の販売はシミュレーション' in case
    assert '共通案より平均0.6%' in comparison
    assert '80〜92%の商品が1面ずつ' in comparison
    assert '実店舗で棚を変えて利益を測った結果ではありません' in comparison
    assert '目線の高さに置くと売れ方がどれだけ変わるかは、この需要の式では扱いません' in sections['why_it_might_work']
