"""Preserve what the three October research reports actually measured."""
from hashlib import sha256
from pathlib import Path

import pytest

from reader_index_revision import OCT26_RECOMMENDATION_ENTRY, before_oct20_stockout_section, before_oct23_prophet_section, before_oct26_recommendation_entry, before_oct19_forecast_section, before_oct26_inventory_entry, before_wrapped_s2_entry

NOTES = Path(__file__).resolve().parents[1] / 'research-data' / 'evidence-notes'
ORIGINAL = NOTES / '2026-10-26-fresh-rec-detail.md'
READABLE = NOTES / '2026-10-26-fresh-rec-detail-readable.md'


def test_preserved_original_and_discoverable_reading_copy():
    assert sha256(ORIGINAL.read_bytes()).hexdigest() == (
        '4799e17cab7a9c1924f45bb8a1e7feb785b990fd1e0c09288d396d2a284d6df5'
    )
    assert f']({ORIGINAL.name})' in READABLE.read_text()
    assert f']({READABLE.name})' in (NOTES / 'README.md').read_text()


def test_live_comparison_estimate_and_observational_claims_are_separate():
    sections = READABLE.read_text().split('\n## ')
    cases = [
        ('PAIR', '2610.30941v1', ('7.5%', '2.1%', '100件', '分母', '信頼区間')),
        ('OneLatent', '2610.30675v1', ('各群5%', '7日間', '2.566%', '5.157%', '直接数えた値ではありません', '17.49倍')),
        ('LARA', '2610.30423v1', ('0.31%', '4つの記録項目がなく', '上乗せ効果の検証にはなりません')),
    ]
    for title, version, facts in cases:
        section = next(x for x in sections if x.startswith(title))
        assert f'https://arxiv.org/html/{version}' in section
        assert '継続確認（Watch）' in section
        assert all(f in section for f in facts)


def test_index_addition_preserves_every_previously_reviewed_byte():
    current = before_oct23_prophet_section(before_oct20_stockout_section(before_oct19_forecast_section(before_oct26_inventory_entry(before_wrapped_s2_entry((NOTES / "README.md").read_bytes())))))
    baseline = before_oct26_recommendation_entry(current)
    assert sha256(baseline).hexdigest() == (
        "36561f5adf44b34ff95c3972b392496a43178f78160be025b1ac44f88a2eb289"
    )
    with pytest.raises(AssertionError):
        before_oct26_recommendation_entry(baseline)
    with pytest.raises(AssertionError):
        before_oct26_recommendation_entry(current + OCT26_RECOMMENDATION_ENTRY)
