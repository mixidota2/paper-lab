from pathlib import Path
import runpy

import pytest

from joint_price_replenishment import (
    PATH, before_inspection_budget, ids, promotion_plan_cutoff_receipt,
)
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]


def test_equal_rankings_within_stores_do_not_imply_equal_global_allocations():
    a,b=runpy.run_path(str(ROOT/'tools/inspection_budget_example.py'))['example']()
    assert a['store_order']==b['store_order']=={'A':[1,3,2,4], 'B':[1,2,3,4]}
    assert a['within_mixed_windows_hits']==b['within_mixed_windows_hits']=={'A':2}
    assert (a['pooled_inspections'],a['hits'],a['misses'])==([['A',1],['A',3]],2,0)
    assert (b['pooled_inspections'],b['hits'],b['misses'])==([['B',1],['B',2]],0,2)


def test_guide_distinguishes_the_papers_task_from_lab_allocation_and_keeps_prior_sections():
    raw=(ROOT/PATH).read_bytes()
    assert ids(before_inspection_budget(ROOT,PATH,raw))==promotion_plan_cutoff_receipt(ROOT)['after']
    page=markdown_to_html(raw.decode())
    assert page.count('id="inspection-budget-across-stores"')==1
    section=page.split('id="inspection-budget-across-stores"',1)[1]
    for v in ('64時点','点数の高い8時点','0と正の値が両方ある区間だけ','2店あわせて2回',
              'B店の4時点には問題がありません','A店の第1・第3時点','B店の第1・第2時点','同じ点検回数'):
        assert v in section
    with pytest.raises(AssertionError):
        before_inspection_budget(ROOT,PATH,raw.replace('2店あわせて2回'.encode(),'2店あわせて3回'.encode(),1))
