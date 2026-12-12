from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import pytest

from cainz_category_shelf import before_cainz_category_shelf
from layout_comparison_revision import PATHS, before_layout_comparison, comparisons, layout_comparison_hash
from paper_lab.build import build

ROOT=Path(__file__).resolve().parents[1]


def test_reading_additions_reconstruct_the_reviewed_old_files():
    rows=comparisons(ROOT)
    assert rows.keys()==PATHS
    for path in PATHS:
        current=before_cainz_category_shelf(ROOT, path, (ROOT/path).read_bytes())
        prior=before_layout_comparison(ROOT,path,current)
        assert layout_comparison_hash(ROOT,path,sha256(prior).hexdigest(),'sha256')==sha256(current).hexdigest()
        with pytest.raises(AssertionError):
            before_layout_comparison(ROOT,path,current+b'\n')
        with pytest.raises(AssertionError):
            layout_comparison_hash(ROOT,path,sha256(current).hexdigest(),'sha256')


def test_site_retains_the_bases_and_study_limits(tmp_path):
    assert len(build(root=ROOT,site_dir=tmp_path))==125
    for slug,anchor,phrases in (
        ('store-layout-fixed-counts','edirisinghe-munson-foodmart',('架空の取引データ','18部門と107サブカテゴリ','19期','BARON','CPLEX','3指標すべて','実店舗で買い物客の行動や利益の変化を測った結果ではない')),
        ('shelf-decisions','uludag-temporary-display',('16日間','117,041.70','115,120.89','140,708.59','22.2%','導入後に測った売上','どの案をいつ実施したか')),
    ):
        html=(tmp_path/'guides'/f'{slug}.html').read_text()
        assert html.count(f'id="{anchor}"')==1 and f'href="#{anchor}"' in html
        assert all(v in html for v in phrases)
    d=Decimal
    assert ((d('140708.59')/d('115120.89')-1)*100).quantize(d('0.1'))==d('22.2')
    assert ((d('140708.59')/d('117041.70')-1)*100).quantize(d('0.1'))!=d('22.2')
