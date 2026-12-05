"""Keep the earlier evidence, with discoverable and exact Japanese reading copies."""
from hashlib import sha256
from pathlib import Path
import re
from subprocess import check_output
from decimal import Decimal
from math import exp, isclose

ROOT = Path(__file__).resolve().parents[1] / 'research-data'
SHELF = ROOT / 'shelf'
RECORDS = {
    'chu-2009': (
        '731977357ebff2f8843e89e751180b627514b55bc995d07932349bf092c7d16a',
        'accc102d93c82b9ba76b4d7cab3ed04a8bf1c9063d4f9fe2437e0b674d1ac585',
        ('HK$4,550','HK$5,202','HK$5,681.53','24.8688%','9.2182%','1,579.5 cm','3,159 cm'),
    ),
    'display-variety-2023': (
        'c84258fa5bc03b99f31615515ae819ca207cffabe4f7577af26778aad2c7b387',
        '4163732ea70e56b4d03ccd2eeb65c75dca4a8af1f73b087b17648e0fc505b443',
        ('p<0.10','−0.137','0.082','0.872','0.85%','[0.7425092,1.0240036]'),
    ),
}


def test_shelf_index_links_to_summary_and_both_versions():
    index = (SHELF/'README.md').read_bytes()
    additions = ('target-small-format-facings-2023-ja.md', 'taiwan-seven-eleven-planogram-2025-ja.md',
                 'dm-stock-count-priorities-2023-ja.md')
    index_without_target = index
    for path in additions:
        rows = [line for line in index.splitlines(keepends=True) if f']({path})'.encode() in line]
        assert len(rows) == 1
        index_without_target = index_without_target.replace(rows[0], b'', 1)
    assert sha256(index_without_target).hexdigest()=='02100ea059ab9f5ad0905ce0deb1d46bd604e3068e09e242afa90fdf994eb873'
    links = re.findall(r'\]\(([^)]+)\)', index.decode())
    assert set(links) == {'shelf-allocation-evidence-2026-10-29.md', *additions,
                         *(f'{name}{suffix}.md' for name in RECORDS for suffix in ('','-ja'))}
    assert all((SHELF/target).is_file() for target in links)
    assert '[棚割りの事例資料](shelf/)' in (ROOT/'README.md').read_text()
    assert 'Sachseほかの日本語版も同日に原著を読み直し' in index.decode()


def test_japanese_reading_copy_keeps_links_and_distinguishes_measured_and_modeled():
    for name,(before,after,anchors) in RECORDS.items():
        original, japanese = ((SHELF/f'{name}{suffix}.md').read_bytes() for suffix in ('','-ja'))
        assert sha256(original).hexdigest() == before
        assert sha256(japanese).hexdigest() == after
        def urls(data):
            return sorted(re.findall(rb'https://[^\s)]+',data))
        assert urls(original) == urls(japanese)
        assert all(anchor.encode() in original and anchor.encode() in japanese for anchor in anchors)
        assert '実測'.encode() in japanese and '数値の照合'.encode() in japanese



def test_chu_figure_review_keeps_model_estimates_separate_from_a_store_trial():
    # Check the historical reading copy and the new, source-checked copy independently.
    prior = '6144ac8c1468d8a1cd30c328879bd3d8e757dd61'
    for name, digest in {
        'chu-2009-ja.md': 'a55ccb9a5b899d6b79e8ccbe5f2bf633393052b08ad38ff7366c070ea6bbbf66',
        'README.md': 'df9632cb56fd6b63d1fd675d12f2a941252f6c392da2cf4f32caab148737e9ec',
    }.items():
        historical = check_output(['git', 'show', f'{prior}:research-data/shelf/{name}'], cwd=ROOT.parent)
        assert sha256(historical).hexdigest() == digest

    reviewed = (SHELF / 'chu-2009-ja.md').read_text()
    assert ('図4では、R2の区画に置く商品の幅は合計128.7 cmです。'
            '区画の長さは121.5 cmなので、7.2 cm分が収まりません。') in reviewed
    assert Decimal('128.7') - Decimal('121.5') == Decimal('7.2')
    assert '同じページに平均粗利が20%増えるとも書いています。約25%の計算と条件がどう違うかは明記されていません。' in reviewed
    assert '提案どおりに並べて測った数字ではありません' in reviewed
    assert '調整後にすべての棚に収まったか、そのとき見積もりがいくらになったかは報告していません' in reviewed
    index = (SHELF / 'README.md').read_text()
    assert 'Chuの日本語版は、2026年12月5日に原著の図表と照合しました' in index
    assert 'Sachseほかの日本語版' in index



def test_sachse_separates_sale_units_from_profit_and_preserves_limits():
    prior = '6144ac8c1468d8a1cd30c328879bd3d8e757dd61'
    original = check_output(
        ['git', 'show', f'{prior}:research-data/shelf/display-variety-2023-ja.md'],
        cwd=ROOT.parent,
    )
    assert sha256(original).hexdigest() == '679603568c4a3cdb7731d41f652ea8f7875498851498bd1fd758ce2ce9fca5c3'
    reviewed = (SHELF / 'display-variety-2023-ja.md').read_text()
    for fact in (
        'どの特設台も合計42面',
        '店舗を無作為に割り付けたという記載もありません',
        '店舗全体の売上や利益が12.8%減ったという意味ではありません',
        '現行の面数配分に対して0.85%',
        'どちらの利益も同じモデルで見積もった値',
        '商品をどの位置に置くかは、この計算では決めていません',
        '店頭で実際に使って利益を測ったことも、確認した節には記載がありません',
    ):
        assert fact in reviewed
    assert round(exp(-0.137), 7) == 0.8719702
    assert round((1 - exp(-0.137)) * 100, 1) == 12.8
    assert not isclose((1 - 0.887) * 100, 12.8)
    assert 4 + 3 + 14 * 2 + 7 == 42
