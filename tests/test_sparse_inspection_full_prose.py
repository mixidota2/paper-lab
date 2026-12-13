from pathlib import Path
import hashlib
import json
import re

import pytest
import yaml

from prose_preservation import (before_sparse_inspection_full_prose, before_tsfm_overview_reference,
                               sparse_inspection_full_prose_hash, tsfm_overview_reference_hash,
                               before_tsfm_overview_competitors, tsfm_overview_competitors_hash)

R=Path(__file__).resolve().parents[1]
P='papers/tsfm-sparse-event-ranking/'
C='paper_lab/sparse05.py'


def test_sparse_review_keeps_result_generator_and_render_contracts():
    rows=json.loads((R/'tests/sparse_inspection_full_prose_hashes.json').read_text())['files']
    assert rows.keys()=={C,*(P+n for n in ('README.md','lab.yaml','mapping.md','method.md','results.json','run.py'))}
    def pair(path):
        new=(R/path).read_bytes()
        return before_sparse_inspection_full_prose(R,path,new),new
    for path in rows:
        prior,new=pair(path)
        assert (prior==new)==(path in (P+'run.py',P+'results.json'))
        underlying = sparse_inspection_full_prose_hash(R, path, hashlib.sha256(prior).hexdigest())
        assert underlying == hashlib.sha256(before_tsfm_overview_reference(R, path, new)).hexdigest()
        ref = tsfm_overview_reference_hash(R, path, underlying)
        assert ref == hashlib.sha256(before_tsfm_overview_competitors(R, path, new)).hexdigest()
        assert tsfm_overview_competitors_hash(R, path, ref) == hashlib.sha256(new).hexdigest()
        with pytest.raises(AssertionError):
            before_sparse_inspection_full_prose(R,path,new+b'\n')
    data=json.loads((R/(P+'results.json')).read_bytes())
    assert len(data['distribution_frames'])==99
    assert len(data['reported'])==5 and sum(len(x['rows']) for x in data['scenarios'])==8
    out=[]
    for raw in pair(C):
        ctx={}
        exec(compile(raw,C,'exec'),ctx)
        out.append(ctx['widget'](data))
    a,b=out
    assert a!=b
    for pattern in (r'<script(?: [^>]*)?>(.*?)</script>',r'<(?:input|select|circle|rect|polyline|path)[^>]*>',r'<td>([\d,%.−+]+)</td>'):
        assert re.findall(pattern,a,re.S)==re.findall(pattern,b,re.S)


def test_sparse_top_eight_does_not_change_what_the_paper_comparison_measures():
    sec=yaml.safe_load((R/(P+'lab.yaml')).read_bytes())['sections']
    ov=sec['overview']
    assert all(s in ov for s in ('64時点','5つ','12種類','最大0.031','30組中29組','全体が0を上回りました','LightGBM','全時点が0になる区間を見分けられるかは分かりません'))
    assert not any(s in ov for s in ('Lab','教材','4.79'))
    text=sec['evidence']
    assert '| Favorita | 4.34 | 4.80 | 4.79 | 5.01 | 4.98 |' in text
    assert '| M5 | 2.87 | 3.18 | 3.16 | 3.22 | 3.27 |' in text
    assert '実際に8時点を確認したときの平均件数とは言えない' in text
    assert 'NYC taxiのChronos-2で0.057' in text
    assert ov.strip() in (R/(P+'README.md')).read_text()



def test_tsfm_overview_preserves_original_experiment_and_clears_baseline_scope():
    path = P + 'lab.yaml'
    raw = (R/path).read_bytes()
    old = before_tsfm_overview_reference(R, path, raw)
    reference = before_tsfm_overview_competitors(R, path, raw)
    before, after = map(yaml.safe_load, (old, reference))
    prior = before['sections'].pop('overview')
    latest = after['sections'].pop('overview')
    assert latest != prior and before == after
    assert all(a in latest for a in ('検証用データ', 'ニューヨークのタクシー', '最大0.031',
                                      'AmazonとM5', '30組中29組', '過去の観測値から直接学ぶLightGBM'))
    before_readme = before_tsfm_overview_reference(R, P+'README.md', (R/(P+'README.md')).read_bytes())
    assert prior.encode() in before_readme
    reference_readme = before_tsfm_overview_competitors(R, P+'README.md', (R/(P+'README.md')).read_bytes())
    assert before_readme.replace(prior.encode(), latest.encode(), 1) == reference_readme


def test_tsfm_overview_distinguishes_matched_point_forecasts_from_direct_lightgbm():
    path = P + 'lab.yaml'
    current = (R / path).read_bytes()
    baseline = before_tsfm_overview_competitors(R, path, current)
    old, new = map(yaml.safe_load, (baseline, current))
    summary = new.pop('summary')
    old.pop('summary')
    overview = new['sections'].pop('overview')
    old['sections'].pop('overview')
    assert old == new
    assert all(text in overview for text in (
        '30組中29組', '同じモデルの点予測', 'Wikipediaの閲覧数では6モデルすべてが下回りました',
        'M5では3モデルが上回り、3モデルが下回りました', '点予測で上位だったモデルの一部',
        '発生確率がどれだけ正しいかや、在庫費用が減るかは測っていません',
    ))
    assert '同じモデルの点予測' in summary and '最大0.031' in summary
    for name in ('lab.yaml', 'README.md', 'method.md'):
        path = P + name
        with pytest.raises(AssertionError):
            before_tsfm_overview_competitors(R, path, (R / path).read_bytes() + b'\n')
