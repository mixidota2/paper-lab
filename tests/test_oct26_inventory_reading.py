from hashlib import sha256
from pathlib import Path

from reader_index_revision import before_oct26_inventory_entry, before_wrapped_s2_entry


NOTES = Path(__file__).resolve().parents[1] / "research-data" / "evidence-notes"


def test_original_and_preexisting_reader_index_bytes_are_kept():
    assert sha256((NOTES / "2026-10-26-inventory-findings.md").read_bytes()).hexdigest() == "e516c8c2e32e1db2071a7600a27ebcad8f10b06f31575bc1ef53feb687bb2e51"
    before = before_oct26_inventory_entry(before_wrapped_s2_entry((NOTES / "README.md").read_bytes()))
    assert sha256(before).hexdigest() == "4377fac54d39dcc91d4c3d33517a8e7c593f7ff492890c299a176ff0915fa713"


def test_cost_profit_and_identification_boundaries():
    text = (NOTES / "2026-10-26-inventory-findings-readable.md").read_text()
    for marker in ("商品1個当たり", "0.950", "0.028", "容量に課すペナルティー", "8.9%から8.1%", "8.7%",
                   "店舗に導入して測った数字ではありません", "6.32%", "2.24ポイント", "4.08ポイント",
                   "店舗を無作為に分けた実験ではありません", "(2026-10-26-inventory-findings.md)"):
        assert marker in text
