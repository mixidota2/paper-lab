from hashlib import sha1, sha256
from html import escape
from pathlib import Path
import subprocess

import pytest
import yaml

from paper_result_overviews import before_paper_result_overview
from catalog_summary_revision import THREE_RESULTS_SLUGS, before_catalog_summary, catalog_summary_hash
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
BASE = '03b5fed69bdab03d63bcce1903331720af65b3b3'


def test_catalog_summaries_match_author_report_and_keep_the_article(tmp_path):
    site=tmp_path/'site'
    assert len(build(root=ROOT,site_dir=site))==123
    index=(site/'index.html').read_text()
    expectations=(
        ('モデルの変更と計算済みの比率の削除を同時','40.1%','0.33%'),
        ('106課題と8モデル','76.2点','52.4点','総合点'),
        ('0.3417','0.2624','直した効果までは測っていません'),
    )
    for slug,phrases in zip(THREE_RESULTS_SLUGS,expectations,strict=True):
        path=f'papers/{slug}/lab.yaml'
        published=(ROOT/path).read_bytes()
        new=before_paper_result_overview(ROOT,path,published)
        old=before_catalog_summary(ROOT,path,new)
        assert old==subprocess.check_output(['git','show',f'{BASE}:{path}'],cwd=ROOT)
        for alg,h in (('sha256',lambda x: sha256(x).hexdigest()),('blob',lambda x: sha1(f'blob {len(x)}\0'.encode()+x).hexdigest())):
            assert catalog_summary_hash(ROOT,path,h(old),alg)==h(new)
            with pytest.raises(AssertionError):
                catalog_summary_hash(ROOT,path,h(new),alg)
        with pytest.raises(AssertionError):
            before_catalog_summary(ROOT,path,new+b'\n')
        a,b=map(yaml.safe_load,(old,new))
        prior,s=a.pop('summary'),b.pop('summary')
        if slug=='harness-bench':
            old_impl=a['sections']['implementation']
            link='[論文の概要と再実行の手順をダウンロード](../downloads/harness-bench/README.md)'
            assert b['sections']['implementation']==old_impl+'\n\n'+link
            b['sections']['implementation']=old_impl
        assert prior!=s and a==b and all(v in s for v in phrases)
        assert all(x not in s for x in ('Lab','教材','自作例'))
        pdf=(site/'papers'/f'{slug}.html').read_text()
        f=escape(s)
        assert f'<p class="summary">{f}</p>' in index
        assert f'<p class="lede">{f}</p>' in pdf and f'<meta name="description" content="{f}">' in pdf
        assert (site/'downloads'/slug/'lab.yaml').read_bytes()==published
