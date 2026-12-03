from difflib import SequenceMatcher
from fractions import Fraction
from itertools import product
from pathlib import Path
import runpy

import pytest

from paper_lab.build import build
from shelf_reader_followup import (
    LAYOUT, before_shelf_reader_followup, before_shelf_sequence, identities,
    shelf_reader_followup_hash,
)

ROOT = Path(__file__).resolve().parents[1]


def test_only_reviewed_source_bytes_are_accepted():
    path = LAYOUT
    current = (ROOT / path).read_bytes()
    prior = before_shelf_reader_followup(ROOT, path, current)
    for alg, original in identities(prior).items():
        assert shelf_reader_followup_hash(ROOT, path, original, alg) == identities(current)[alg]
        with pytest.raises(AssertionError):
            shelf_reader_followup_hash(ROOT, path, identities(current)[alg], alg)
    for bad in (current + b'\n', prior):
        with pytest.raises(AssertionError):
            before_shelf_reader_followup(ROOT, path, bad)
    if path == LAYOUT:
        ops = SequenceMatcher(
            a=prior.splitlines(), b=before_shelf_sequence(ROOT, path, current).splitlines(), autojunk=False,
        ).get_opcodes()
        assert [tag for tag, *_ in ops if tag != 'equal'] == ['insert', 'insert']


def test_move_budget_and_paired_randomization_numbers():
    code = runpy.run_path(ROOT / 'tools/store_layout_fixed_counts_example.py')
    previous = code['FIXED_CURRENT']
    feasible = [x for x in code['layouts']() if code['connected'](x)]
    assert len(feasible) == 16

    def moves(x):
        return sum(a != b for a, b in zip(previous, x, strict=True))

    def value(x, bonus):
        return code['scores'](x, bonus)[2]

    for bonus, wanted in [(6, [0, 1, 4, 16, 17]), (8, [0, 0, 4, 16, 16])]:
        assert [
            max(value(x, bonus) for x in feasible if moves(x) <= limit) - value(previous, bonus)
            for limit in (0, 2, 4, 6, 8)
        ] == wanted
    assert sum(moves(x) == 2 for x in feasible) == 4
    assert max(value(x, 8) for x in feasible if moves(x) <= 4) == 112
    assert max(value(x, 8) for x in feasible if moves(x) <= 6) == 124

    def extremal_count(differences):
        return sum(
            abs(sum(sign * diff for sign, diff in zip(signs, differences, strict=True)))
            >= abs(sum(differences))
            for signs in product((-1, 1), repeat=len(differences))
        )

    observed = [50, 40, 25, 20, 15, 10]
    assert Fraction(sum(observed), len(observed)) == Fraction(80, 3)
    assert extremal_count(observed) == 2
    assert extremal_count(observed[:-1] + [-10]) == 4
    assert extremal_count(observed[:4]) == 2


def test_rendered_examples_keep_link_targets_and_synthetic_scope(tmp_path):
    assert len(build(root=ROOT, site_dir=tmp_path)) == 122
    guide = (tmp_path / 'guides/store-layout-fixed-counts.html').read_text()
    assert all(x in guide for x in ('112点', '124点', '確率は2分の1', '3.125%', '6.25%', '架空の例'))
    assert 'store_layout_connected_greedy.py' in guide
    assert 'store_layout_swap_sequence.py' in guide
