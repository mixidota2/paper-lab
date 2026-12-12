"""Check the fictional sales-area example against the authored table."""
from pathlib import Path
import re

import pytest

from aisle_entry_search import PATH, before_store_layout_catchment
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]
ANCHOR = 'id="compare-catchments-not-neighboring-stores"'


def test_store_contrast_can_disagree_with_total_margin_after_cost():
    raw = (ROOT / PATH).read_text()
    section = raw.split(ANCHOR, 1)[1].split('### 比較店でも、客が見る売場を確かめる', 1)[0]
    rows = re.findall(r'\| [^|]+ \| (\d+)万円 \| (\d+)万円 \| [＋−]?\d+万円 \|', section)
    a, b, reference = [(int(x), int(y)) for x, y in rows]
    da, db, reference_delta = [after - before for before, after in (a, b, reference)]
    assert da - db == 24
    catchment_adjusted = da + db - reference_delta
    assert catchment_adjusted == 0 and catchment_adjusted - 3 == -3
    assert '同じ客が店Bから店Aに買い先を変えたかは分からない' in section
    assert '商圏をまたぐ買い物' in section
    assert '<table>' in markdown_to_html(section)


def test_catchment_replay_detects_unreviewed_change():
    raw = (ROOT / PATH).read_bytes()
    assert ANCHOR.encode() not in before_store_layout_catchment(ROOT, PATH, raw)
    with pytest.raises(AssertionError):
        before_store_layout_catchment(ROOT, PATH, raw.replace('112万円'.encode(), '113万円'.encode(), 1))
