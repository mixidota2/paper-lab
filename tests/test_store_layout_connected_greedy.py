import unittest
from unittest.mock import patch
from tools.store_layout_connected_greedy import build, run, example

class Comparison(unittest.TestCase):
    def test_feasible_builds(self):
        for first in ('A','B'):
            for pair in (False, True):
                with self.subTest(first=first,pair=pair):
                    x, path, count = build(first,pair)
                    self.assertTrue(example.connected(x))
                    self.assertEqual(len(path),example.COUNTS[first])
                    self.assertEqual(len({tuple(step['cell_1_based']) for step in path}),len(path))
                    self.assertLess(count,50)
    def test_greedy_does_not_enumerate_complete_layouts(self):
        with patch.object(example,'layouts',side_effect=AssertionError('enumerated')):
            self.assertTrue(example.connected(build('A',True)[0]))
    def test_oracle_and_gaps(self):
        outcome = run()
        self.assertEqual(outcome['exact_feasible_count'],16)
        self.assertEqual(outcome['exact_full_objective']['total'],124)
        self.assertIsNone(outcome['methods']['unconstrained_greedy']['gap_points'])
        self.assertEqual(outcome['methods']['current']['gap_points'],16)
        wanted = {'grow_A_position':123,'grow_B_position':123,'grow_A_pair':115,'grow_B_pair':124}
        self.assertEqual({k:outcome['methods'][k]['total'] for k in wanted},wanted)
        for name,r in outcome['methods'].items():
            if r['feasible']:
                self.assertEqual(r['gap_points'],124-r['total'])
                self.assertGreaterEqual(r['gap_points'],0)


def test_guide_addition_preserves_exact_prior():
    from pathlib import Path
    from shelf_reader_followup import LAYOUT, before_shelf_connected_greedy

    root = Path(__file__).resolve().parents[1]
    guide = (root / LAYOUT).read_bytes()
    prior = before_shelf_connected_greedy(root, guide)
    heading = '### 売場をつないだまま棚を1本ずつ決める'.encode()
    assert heading in guide and heading not in prior
