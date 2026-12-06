"""Pin the exact public card copy without touching article content or experiments."""
from hashlib import sha1, sha256
from html import escape
from pathlib import Path

import pytest
import yaml

from catalog_summary_revision import SLUGS, before_catalog_summary, catalog_summary_hash
from paper_lab.build import build
from paper_result_overviews import before_paper_result_overview

ROOT = Path(__file__).resolve().parents[1]


def test_catalog_summary_changes_only_its_three_fields_and_rejects_mutations(tmp_path):
    rendered=tmp_path/'site'
    build(root=ROOT,site_dir=rendered)
    index=(rendered/'index.html').read_text()
    report_keys=(('3つ以上','期待収益','最悪'), ('2025年4月','海外商品で1日','国内商品で2日','シミュレーション'),
                 ('237商品','平均4.0%','実測した利益ではありません'))
    for slug, keys in zip(SLUGS,report_keys,strict=True):
        path=f'papers/{slug}/lab.yaml'
        raw=(ROOT/path).read_bytes()
        after=before_paper_result_overview(ROOT,path,raw)
        prior=before_catalog_summary(ROOT,path,after)
        original, latest=map(yaml.safe_load,(prior,after))
        old,new=original.pop('summary'),latest.pop('summary')
        assert old!=new and original==latest and all(k in new for k in keys)
        assert all(k not in new for k in ('Lab','教材'))
        for f,name in ((lambda b:sha256(b).hexdigest(),'sha256'),(lambda b:sha1(f'blob {len(b)}\0'.encode()+b).hexdigest(),'blob')):
            assert catalog_summary_hash(ROOT,path,f(prior),name)==f(after)
            with pytest.raises(AssertionError):
                catalog_summary_hash(ROOT,path,f(after),name)
        with pytest.raises(AssertionError):
            before_catalog_summary(ROOT,path,after+b'\n')
        article=(rendered/'papers'/f'{slug}.html').read_text()
        encoded=escape(new)
        assert f'<p class="summary">{encoded}</p>' in index
        assert f'<p class="lede">{encoded}</p>' in article and f'<meta name="description" content="{encoded}">' in article
        assert (rendered/'downloads'/slug/'lab.yaml').read_bytes()==raw
