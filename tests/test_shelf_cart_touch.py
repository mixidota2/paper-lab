from decimal import Decimal
from pathlib import Path

import pytest

from cainz_category_shelf import PATH, before_shelf_cart_touch, read_ids, reynolds_receipt
from paper_lab.build import markdown_to_html

ROOT = Path(__file__).resolve().parents[1]


def test_study2_preserves_the_previous_guide_and_names_both_comparison_groups():
    raw = (ROOT / PATH).read_bytes()
    assert read_ids(before_shelf_cart_touch(ROOT, PATH, raw)) == reynolds_receipt(ROOT)['after']
    html = markdown_to_html(raw.decode())
    assert html.count('id="streicher-aisle-cart-touch"') == 1
    study2 = html.split('id="streicher-aisle-cart-touch"',1)[1].split('id="uludag-temporary-display"',1)[0]
    for token in ('280人','298人','578人','商品に触れたり、手に取って調べたりした回数',
                  'カートを使った客どうし','カートを使わなかった客どうし',
                  '各グループの台があった週を基準','購入率や売上の倍率ではありません',
                  'カートの有無も無作為に割り付けていません',
                  'https://doi.org/10.1371/journal.pone.0346492.g004'):
        assert token in study2
    assert '約7.05倍' in study2
    assert f'約{Decimal("7.05") * Decimal("0.54"):.2f}倍' in study2
    for token in ('109人で計28回','111人で計201回','171人で計58回','187人で計240回',
                  '回帰分析全体を再現したわけではありません','https://osf.io/kzpg3/'):
        assert token in study2
    assert f'約{(Decimal(201)/111)/(Decimal(28)/109):.2f}倍' in study2
    assert f'約{(Decimal(240)/187)/(Decimal(58)/171):.2f}倍' in study2
    assert 'href="#streicher-aisle-cart-touch"' in html
    with pytest.raises(AssertionError):
        before_shelf_cart_touch(ROOT, PATH, raw.replace(b'7.05', b'7.50', 1))
