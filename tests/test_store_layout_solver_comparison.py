from pathlib import Path
import json

import pytest

from aisle_entry_search import PATH, before_store_layout_solver
from paper_lab.build import markdown_to_html
from tools.store_layout_solver_comparison import PAIRS, assignment_scores, block_problem, ex

ROOT = Path(__file__).resolve().parents[1]


def test_mip_rows_and_scores_on_every_connected_layout():
    blocks, weights, rows = block_problem(ex.AB_BONUS)
    assert (len(blocks), len(weights), len(rows)) == (108, 136, 99)
    assert len(set(blocks)) == 108
    units, matrix = assignment_scores()
    assert {c: units.count(c) for c in ex.COUNTS} == ex.COUNTS
    assert len(matrix) == len(ex.POS) and all(len(row) == len(ex.POS) for row in matrix)
    for layout in ex.layouts():
        if not ex.connected(layout):
            continue
        x = [int(all(layout[i] == cat for i in slots)) for cat, slots in blocks]
        z = [int(layout[p] == 'A' and layout[q] == 'B') for p, q in PAIRS]
        point = x + z
        assert sum(x) == len(ex.COUNTS)
        assert all(lower <= sum(a * b for a, b in zip(row, point, strict=True)) <= upper
                   for row, lower, upper in rows)
        assert sum(a * b for a, b in zip(weights, point, strict=True)) == ex.scores(layout)[2]


def test_saved_solver_results_match_independent_enumeration_and_guide():
    saved = json.loads((ROOT / 'tests/store_layout_solver_result.json').read_text())
    assert saved['scipy'] == '1.17.0'
    reference = ex.run()['cases']
    for key, case, index in [('assignment', 'counts_only', 'position'),
                             ('blocks_position', 'connected_additive', 'position'),
                             ('blocks_pairs', 'connected_with_pairs', 'total')]:
        receipt = saved[key]
        layout = ''.join(receipt['rows'])
        assert ex.valid_counts(layout)
        assert ex.connected(layout) is (key != 'assignment')
        assert tuple(receipt[j] for j in ('position', 'pair', 'total')) == ex.scores(layout)
        assert receipt['optimized'] == receipt[index] == reference[case][index]
        if key != 'assignment':
            assert receipt['relative_gap'] == 0
            assert receipt['upper_bound'] == receipt['optimized']
    raw = (ROOT / PATH).read_bytes()
    before = before_store_layout_solver(ROOT, PATH, raw)
    anchor = 'id="fixed-count-solver-comparison"'
    assert anchor not in before.decode()
    page = markdown_to_html(raw.decode())
    section = page.split(anchor, 1)[1].split('売場をつないだまま棚を1本ずつ決める', 1)[0]
    assert section.count('<table>') == 1
    assert all(s in section for s in ('97点', '91点', '124点', '候補を作る時間', '配置を変えたときの売上や粗利も測っていない'))
    with pytest.raises(AssertionError):
        before_store_layout_solver(ROOT, PATH, raw + b'\n')
