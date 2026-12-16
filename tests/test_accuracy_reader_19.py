from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from accuracy_reader_19 import (
    PAPER, PATHS, accuracy_reader_19_hash, before_accuracy_reader_19, ids,
)
from paper_result_overviews import before_paper_result_overview
from prose_preservation import accuracy_service_scope_hash, before_accuracy_service_scope
from test_paper_overviews import before_full_article_rewrites

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('path', sorted(PATHS))
def test_rewrite_keeps_each_historical_file_and_pins_both_id_algorithms(path, tmp_path):
    cur = (ROOT / path).read_bytes()
    old = before_accuracy_reader_19(ROOT, path, cur)
    assert old != cur and old == (ROOT / 'tests/accuracy_reader_archive' / Path(path).name).read_bytes()
    for algorithm in ('sha256', 'blob'):
        oldest = before_accuracy_service_scope(ROOT, path, old)
        previous = accuracy_service_scope_hash(ROOT, path, ids(oldest)[algorithm], algorithm)
        assert previous == ids(old)[algorithm]
        assert accuracy_reader_19_hash(ROOT, path, previous, algorithm) == ids(cur)[algorithm]
        with pytest.raises(AssertionError):
            accuracy_reader_19_hash(ROOT, path, ids(cur)[algorithm], algorithm)
    assert before_paper_result_overview(ROOT, path, cur) != cur
    assert before_full_article_rewrites(ROOT, path, cur) != cur

    for other in (old, cur + b'\n', cur[:-1] + b' '):
        with pytest.raises(AssertionError):
            before_accuracy_reader_19(ROOT, path, other)
    with pytest.raises(AssertionError):
        before_paper_result_overview(ROOT, path, cur + b'\n')

    (tmp_path / 'tests/accuracy_reader_archive').mkdir(parents=True)
    name = 'tests/accuracy_reader_19.json'
    (tmp_path / name).write_bytes((ROOT / name).read_bytes())
    (tmp_path / 'tests/accuracy_reader_archive' / Path(path).name).write_bytes(old + b'\n')
    with pytest.raises(AssertionError):
        before_accuracy_reader_19(tmp_path, path, cur)


def assert_method_aggregations(prose):
    main, table_v = prose.split('\n\n表VのMASEは', 1)
    table_v = table_v.split('\n###', 1)[0]
    assert '直近3観測を平均した予測' in main and 'Naiveは直近1観測' in main
    assert '`d` がゼロなら `e`' in main
    assert '表IIIと実注文の予測精度の順位' in main and '6か月間を一つの予測' in main
    assert '品目について上の値を平均' in main
    assert 'Σe/Σd' not in main and 'Σe/Σd' in table_v
    assert '誤差の合計が0なら値は定義できません' in table_v
    assert '品目ごとの比の平均ではない' in table_v


def assert_evidence_scopes(sections, mapping):
    over = sections['overview']
    lab_paper, _, lab = mapping.partition('## Labの検証')
    assert '20,330件' in over and '38手法' in over and 'シミュレーション' in over
    assert '実際の補充手順は変えていません' in over
    assert '−0.555' in over and '−0.278' in over and 'p＝0.09' in over
    assert '品目別に測った充足指標は77.5%から92.0%' in over
    assert '注文全体で測った完納率も、本文で54%から63%' in over
    assert '注文全体の完納率の54%から63%' in sections['evidence']
    assert '| 77.5% | 92.0% |' in sections['evidence']
    assert '補充規則の目標90%' in sections['evidence']
    assert '実際の達成率でも信頼水準でもありません' in sections['evidence']
    assert not any(x in over for x in ('Lab', '144件', '47.9%', '−0.555264'))
    assert not any(x in lab_paper for x in ('144件', '47.9%', '−0.555264'))
    assert all(x in lab for x in ('144件', '47.9%から97.9%', '−0.555264'))
    assert all(x in sections['results'] for x in ('144件', 'NOT OBSERVED', '−0.555264'))


def test_denominators_and_evidence_scope_reject_semantic_mutations():
    directory = ROOT / PAPER
    method = (directory / 'method.md').read_text()
    mapping = (directory / 'mapping.md').read_text()
    sections = yaml.safe_load((directory / 'lab.yaml').read_text())['sections']
    assert_method_aggregations(method)
    assert_evidence_scopes(sections, mapping)
    for old, misleading in (
        ('直近3観測を平均', '直近1観測を平均'),
        ('品目について上の値を平均', '品目の誤差を足して比を取る'),
        ('品目ごとの比の平均ではない', '品目ごとの比を平均する'),
        ('誤差の合計が0なら値は定義できません', '誤差の合計が0なら予測誤差を使います'),
        ('値を平均しました', '値を平均しました（Σe/Σd）'),
    ):
        assert old in method
        with pytest.raises(AssertionError):
            assert_method_aggregations(method.replace(old, misleading, 1))
    for key, old, misleading in (
        ('overview', '品目別に測った充足指標', '注文全体の完納率'),
        ('overview', '実際の補充手順は変えていません', '実店舗で補充手順を変えました'),
        ('overview', '注文全体で測った完納率も', '品目別の充足指標も'),
        ('overview', '著者らは工業部品', 'Labは人工注文144件で著者らは工業部品'),
        ('evidence', '補充規則の目標90%', '実測の完納率90%'),
        ('evidence', '| 77.5% | 92.0% |', '| 54% | 63% |'),
        ('results', 'NOT OBSERVED', 'REPRODUCED'),
    ):
        assert old in sections[key]
        bad = deepcopy(sections); bad[key] = bad[key].replace(old, misleading, 1)
        with pytest.raises(AssertionError):
            assert_evidence_scopes(bad, mapping)
    with pytest.raises(AssertionError):
        assert_evidence_scopes(sections, '人工注文144件の差。' + mapping)


def test_catalog_render_shows_author_results_and_keeps_download_bytes(tmp_path):
    from paper_lab.build import build
    build(ROOT, site_dir=tmp_path)
    article = (tmp_path / 'papers' / 'accuracy-not-service-intermittent-demand.html').read_text()
    chapter = article.split('id="overview"', 1)[1].split('</section>', 1)[0]
    assert '20,330件' in chapter and '77.5%から92.0%' in chapter and '54%から63%' in chapter
    assert not any(x in chapter for x in ('144件', '47.9%', '−0.555264'))
    assert 'Σe/Σd' in article and '6か月間を一つの予測' in article
    for path in sorted(PATHS):
        name = Path(path).name
        assert (tmp_path / 'downloads' / 'accuracy-not-service-intermittent-demand' / name).read_bytes() == (ROOT / path).read_bytes()


def test_original_shared_hash_chain_accepts_only_reviewed_edition():
    import json
    from prose_preservation import reading_prose_hash

    early = json.loads((ROOT / 'tests/reading_prose_revision_hashes.json').read_text())['files']
    original = json.loads((ROOT / 'tests/accuracy_full_rewrite_hashes.json').read_text())['files']
    assert PATHS <= original.keys()
    for path, row in original.items():
        current = ids((ROOT / path).read_bytes())
        for algorithm in ('sha256', 'blob'):
            start = early.get(path, row)['before_' + algorithm]
            assert reading_prose_hash(ROOT, path, start, algorithm) == current[algorithm]
            with pytest.raises(AssertionError):
                reading_prose_hash(ROOT, path, current[algorithm], algorithm)
