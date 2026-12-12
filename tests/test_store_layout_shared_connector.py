"""Five synthetic shelf positions: count feasibility isn't connectivity."""
from itertools import combinations
from pathlib import Path

import pytest

from aisle_entry_search import PATH, before_store_layout_shared_connector
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]
POSITIONS = frozenset(range(5))
LINE = ((0, 1), (1, 2), (2, 3), (3, 4))
CROSS = ((0, 1), (0, 2), (0, 3), (0, 4))


def connected(nodes, edges):
    reached = {min(nodes)}
    while True:
        more = {b for u, v in edges for a, b in ((u, v), (v, u))
                if a in reached and b in nodes}
        if more <= reached:
            return reached == nodes
        reached |= more


def test_a_shared_connector_can_prevent_any_connected_layout():
    layouts = [frozenset(a) for a in combinations(POSITIONS, 3)]
    assert len(layouts) == 10
    outcomes = []
    for edges in (LINE, CROSS):
        assert connected(POSITIONS, edges)
        outcomes.append([a for a in layouts
                         if connected(a, edges) and connected(POSITIONS - a, edges)])
    assert outcomes == [[{0, 1, 2}, {2, 3, 4}], []]


def test_generated_guide_matches_checked_counts_and_preserves_prior_version():
    raw = (ROOT / PATH).read_bytes()
    prior = before_store_layout_shared_connector(ROOT, PATH, raw)
    anchor = 'id="fixed-count-shared-connector"'
    assert anchor not in prior.decode()
    page = markdown_to_html(raw.decode())
    section = page.split(anchor, 1)[1].split('棚どうしの組み合わせと、客が歩く経路をどう評価するか', 1)[0]
    assert section.count('<table>') == 1
    assert all(s in section for s in ('2通り', '0通り', '10通りすべて', '客の歩きやすさや売上は測っていない'))
    with pytest.raises(AssertionError):
        before_store_layout_shared_connector(ROOT, PATH, raw + b'\n')
