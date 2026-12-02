"""Check exact synthetic paths and the guide's displayed constraints."""
import json
from pathlib import Path
import subprocess
import sys

from shelf_reader_followup import LAYOUT, before_shelf_sequence

ROOT = Path(__file__).resolve().parents[1]


def test_swap_sequence_counts_positions_and_midcourse_floor():
    data = json.loads(subprocess.check_output([
        sys.executable, ROOT / 'tools/store_layout_swap_sequence.py',
    ]))
    assert data['synthetic'] and data['feasible_layouts'] == 16
    assert data['undirected_swaps'] == 32
    assert data['first_swap_scores'] == [102, 102, 106, 107]
    assert data['paths']['at_least_start'] is None
    for name, expected in [('no_floor', [108, 106, 111, 115, 124]),
                           ('one_point_below_start', [108, 107, 109, 115, 123, 124])]:
        path = data['paths'][name]
        assert path['swaps'] == len(expected) - 1
        assert [u['score'] for u in path['steps']] == expected
        for a, b in zip(path['steps'][:-1], path['steps'][1:], strict=True):
            aa, bb = ''.join(a['layout']), ''.join(b['layout'])
            coords = [[i // 4 + 1, i % 4 + 1] for i, (u, v) in enumerate(zip(aa, bb, strict=True)) if u != v]
            assert len(coords) == 2 and coords == b['changed_row_col']


def test_guide_receipt_restores_exact_prior_and_keeps_two_paths():
    raw = (ROOT / LAYOUT).read_bytes()
    prior = before_shelf_sequence(ROOT, LAYOUT, raw)
    assert '### 棚を2本ずつ交換するなら'.encode() not in prior
    assert all(s in raw.decode() for s in ('108 → 106 → 111 → 115 → 124',
                                        '108 → 107 → 109 → 115 → 123 → 124',
                                        'この点数は説明用で、売上や粗利ではない。'))
