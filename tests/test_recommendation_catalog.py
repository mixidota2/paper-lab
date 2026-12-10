from hashlib import sha1, sha256
from html import escape
from pathlib import Path
import subprocess

import pytest
import yaml

from catalog_summary_revision import RECOMMENDATION_SLUGS, before_catalog_summary, catalog_summary_hash
from paper_lab.build import build
from pinterest_author_overview import before_pinterest_author_overview

ROOT=Path(__file__).resolve().parents[1]
BASE='5caa3ad9a758ba94f2504b7e27b50a0f5391e8cc'


def test_summary_reports_each_authors_result_and_preserves_all_other_fields(tmp_path):
    site=tmp_path/'site'
    assert len(build(root=ROOT,site_dir=site))==124
    index=(site/'index.html').read_text()
    details=(
        ('1.34%','0.72%','別の比較','2%','最後の順位付けは従来どおり'),
        ('1週間','履歴を処理する部分だけ','1.31%','11.93%','収益関連指標'),
        ('約40%','1.10%','統計的に明確な差が出'),
    )
    for slug,tokens in zip(RECOMMENDATION_SLUGS,details,strict=True):
        from paper_result_overviews import before_paper_result_overview
        p=f'papers/{slug}/lab.yaml'; actual=(ROOT/p).read_bytes()
        now=before_paper_result_overview(ROOT,p,actual)
        old=before_catalog_summary(ROOT,p,now)
        assert old==subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT)
        for alg,h in (('sha256',lambda x:sha256(x).hexdigest()),('blob',lambda x:sha1(f'blob {len(x)}\0'.encode()+x).hexdigest())):
            assert catalog_summary_hash(ROOT,p,h(old),alg)==h(now)
            with pytest.raises(AssertionError):
                catalog_summary_hash(ROOT,p,h(now),alg)
        with pytest.raises(AssertionError):
            before_catalog_summary(ROOT,p,now+b'\n')
        prev,new=map(yaml.safe_load,(old,before_pinterest_author_overview(ROOT,p,now)))
        was,summary=prev.pop('summary'),new.pop('summary')
        if slug == 'oneranker-ads':
            link = '[論文の概要と再実行の手順をダウンロード](../downloads/oneranker-ads/README.md)'
            assert new['sections'].pop('implementation') == prev['sections'].pop('implementation') + '\n\n' + link
        summary=yaml.safe_load(now)['summary']
        assert prev==new and was!=summary and all(k in summary for k in tokens)
        assert all(k not in summary for k in ('Lab','自作例','教材'))
        article=(site/'papers'/f'{slug}.html').read_text()
        s=escape(summary)
        assert f'<p class="summary">{s}</p>' in index
        assert f'<p class="lede">{s}</p>' in article and f'<meta name="description" content="{s}">' in article
        assert (site/'downloads'/slug/'lab.yaml').read_bytes()==actual
