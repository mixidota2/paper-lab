from hashlib import sha1, sha256
from html import escape
from pathlib import Path
import subprocess

import pytest
import yaml

from catalog_summary_revision import SECOND_RECOMMENDATION_SLUGS, before_catalog_summary, catalog_summary_hash
from paper_lab.build import build

ROOT=Path(__file__).resolve().parents[1]
BASE='2a63f549bf709241c670a509ce73a23aa7654d16'


def test_catalog_summaries_state_baseline_scope_and_result_without_touching_overviews(tmp_path):
    site=tmp_path/'site'
    assert len(build(root=ROOT,site_dir=site))==121
    index=(site/'index.html').read_text()
    details=(
        ('Amazonの公開データ3種類','OneRec-Thinkの論文掲載値','上位10件','4.3〜35.3%','NDCG@5','下回った'),
        ('候補検索だけを行うPinRec','0.95%','0.91%','後段の精密な順位付けは両群で同じ'),
        ('5%','2週間','既存の候補検索と予備順位付けを同時に置き換えた','再生回数が1.177%','Kuaishou Liteでは投げ銭総額が2.569%'),
    )
    for slug,tokens in zip(SECOND_RECOMMENDATION_SLUGS,details,strict=True):
        p=f'papers/{slug}/lab.yaml'; now=(ROOT/p).read_bytes()
        old=before_catalog_summary(ROOT,p,now)
        assert old==subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT)
        for alg,h in (('sha256',lambda x:sha256(x).hexdigest()),('blob',lambda x:sha1(f'blob {len(x)}\0'.encode()+x).hexdigest())):
            assert catalog_summary_hash(ROOT,p,h(old),alg)==h(now)
            with pytest.raises(AssertionError):
                catalog_summary_hash(ROOT,p,h(now),alg)
        with pytest.raises(AssertionError):
            before_catalog_summary(ROOT,p,now+b'\n')
        prev,new=map(yaml.safe_load,(old,now))
        was,summary=prev.pop('summary'),new.pop('summary')
        assert prev==new and was!=summary and all(k in summary for k in tokens)
        assert all(k not in summary for k in ('Lab','自作例','教材'))
        article=(site/'papers'/f'{slug}.html').read_text()
        s=escape(summary)
        assert f'<p class="summary">{s}</p>' in index
        assert f'<p class="lede">{s}</p>' in article and f'<meta name="description" content="{s}">' in article
        assert (site/'downloads'/slug/'lab.yaml').read_bytes()==now
