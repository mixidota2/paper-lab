from hashlib import sha256
from html import escape
from pathlib import Path
import subprocess

import pytest
import yaml

from paper_result_overviews import before_paper_result_overview
from catalog_summary_revision import DEMAND_SLUGS, before_catalog_summary, catalog_summary_hash
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
BASE = '2de0b577e6b49e92abcb73b02e6a18b10d0ddaab'


def test_demand_catalog_copy_reports_the_paper_and_keeps_the_exercises(tmp_path):
    site = tmp_path/'site'
    assert len(build(root=ROOT, site_dir=site)) == 125
    index = (site/'index.html').read_text()
    phrases = (
        ('4種類の補正', '22データセット', '1.0667', '1.0818', '実店舗で欠品中の需要'),
        ('676店舗', '図に示した1,077品目の92.2%', '売れなかった日', '売れた日',
         '値引きで増えた販売数は分かりません'),
    )
    for slug, status, expected in zip(DEMAND_SLUGS, ('published', 'draft'), phrases, strict=True):
        path = f'papers/{slug}/lab.yaml'
        live = (ROOT/path).read_bytes()
        new = before_paper_result_overview(ROOT, path, live)
        old = before_catalog_summary(ROOT, path, new)
        assert old == subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT)
        assert catalog_summary_hash(ROOT, path, sha256(old).hexdigest()) == sha256(new).hexdigest()
        with pytest.raises(AssertionError):
            before_catalog_summary(ROOT, path, new+b'\n')
        a, b = map(yaml.safe_load, (old, new))
        before, after = a.pop('summary'), b.pop('summary')
        assert before != after and a == b and b['status'] == status
        assert 'Lab' not in after and all(x in after for x in expected)
        article = (site/'papers'/f'{slug}.html').read_text()
        assert f'<p class="summary">{escape(after)}</p>' in index
        assert f'<p class="lede">{escape(after)}</p>' in article
        assert f'<meta name="description" content="{escape(after)}">' in article
        assert (site/'downloads'/slug/'lab.yaml').read_bytes() == live
