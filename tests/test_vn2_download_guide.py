import json
from pathlib import Path
from statistics import mean

from paper_lab.build import build


ROOT = Path(__file__).resolve().parents[1]
SLUG = "vn2-stockout-catboost"
PAPER = ROOT / "papers" / SLUG


def test_vn2_guide_distinguishes_official_simulator_and_synthetic_sales(tmp_path):
    raw = (PAPER / "README.md").read_bytes()
    paper, artificial = raw.decode().split("## Labの例では、在庫を使い切った週を除くと平均がどう変わるか")
    assert all(token in paper for token in ("599組", "13週", "4週間分", "第3〜8週", "4,334ユーロ", "3,763ユーロ", "https://supchains.com/vn2-inventory-competition/"))
    assert all(token not in paper for token in ('19.375', '4.334ユーロ', '3.763ユーロ'))
    assert '在庫が足りず売り逃した分は翌週に持ち越しません' in paper
    assert '売れずに残った在庫だけを翌週に回します' in paper
    assert '販売記録だけではその週に誰かが買えなかったか' in artificial
    assert '平均はゼロではなく `null`' in artificial
    stats = json.loads((PAPER / 'results.json').read_text())['explorer']
    for stock, excluded in ((12, 8), (20, 5), (22, 2)):
        frame = next(f for f in stats['frames'] if f['value'] == stock)
        demand, actual_sales = (line['values'] for line in frame['lines'])
        sales = [min(stock, n) for n in demand]
        retained = [n for n in sales if n < stock]
        assert sales == actual_sales and len(sales) - len(retained) == excluded
        assert [bar['value'] for bar in frame['bars']] == [
            mean(demand), mean(sales), round(mean(retained), 4) if retained else None
        ]
    build(ROOT, site_dir=tmp_path)
    assert (tmp_path / "downloads" / SLUG / "README.md").read_bytes() == raw
    html = (tmp_path / "papers" / f"{SLUG}.html").read_text()
    assert f'href="../downloads/{SLUG}/README.md"' in html
