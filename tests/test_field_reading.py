from decimal import Decimal
from hashlib import sha1, sha256
from pathlib import Path
import subprocess

import pytest
from cainz_category_shelf import before_cainz_category_shelf
from layout_comparison_revision import before_layout_comparison
import yaml
from ono_inventory_reader_03 import before_ono_inventory_reader_03

from field_reading_revision import PATHS, before_field_reading, field_reading_hash, receipts
from paper_lab.build import build

ROOT = Path(__file__).resolve().parents[1]
BASE = '1066b5cb7885d6da715e9ac6105611be3afed428'


def test_field_reading_reconstructs_exact_previous_files():
    rows = receipts(ROOT)
    assert rows.keys() == PATHS
    for path in PATHS:
        reviewed = before_ono_inventory_reader_03(ROOT, path, (ROOT/path).read_bytes())
        current = before_layout_comparison(ROOT,path,before_cainz_category_shelf(ROOT, path, reviewed))
        old = before_field_reading(ROOT,path,current)
        assert old == subprocess.check_output(['git','show',f'{BASE}:{path}'],cwd=ROOT)
        for alg, calc in (('sha256',lambda b:sha256(b).hexdigest()),
                          ('blob',lambda b:sha1(f'blob {len(b)}\0'.encode()+b).hexdigest())):
            assert field_reading_hash(ROOT,path,calc(old),alg)==calc(current)
            with pytest.raises(AssertionError):
                field_reading_hash(ROOT,path,calc(current),alg)
        with pytest.raises(AssertionError):
            before_field_reading(ROOT,path,current+b'\n')
        if path.startswith('guides/'):
            assert all(not span[2] for span in rows[path]['prior_spans'])


def test_published_scopes_denominators_and_methods(tmp_path):
    assert len(build(root=ROOT,site_dir=tmp_path))==125
    guide = (tmp_path/'guides/store-layout-fixed-counts.html').read_text()
    for phrase in ('64カテゴリと34本の棚','レシート4万枚','1.38ドル','1.14ドル','1.82ドル',
                   '31.9%','3.6%','37.0%','カテゴリごとの棚本数を固定する本ガイドとは条件が異なります',
                   'ケースの計算にCPLEX'):
        assert phrase in guide
    for value, expected in (('1.82','31.9'),('1.43','3.6'),('1.89','37.0')):
        assert ((Decimal(value)/Decimal('1.38')-1)*100).quantize(Decimal('0.1'))==Decimal(expected)
    shelf=(tmp_path/'guides/shelf-decisions.html').read_text()
    assert shelf.count('id="alexander-complement-placement"')==1
    assert 'href="#alexander-complement-placement"' in shelf
    for phrase in ('スーパー10店','似た10店','開始前5週間・実施中9週間・終了後4週間',
                   '統計的に有意な差はありませんでした','棚の位置だけの効果','欠品した時間を販売数と別に記録'):
        assert phrase in shelf
    p=tmp_path/'downloads/ono-inventory-forecast-selection'
    source=ROOT/'papers/ono-inventory-forecast-selection'
    assert (p/'method.md').read_bytes()==(source/'method.md').read_bytes()
    for text in ('評価期間の売上を見てから','安全在庫は各手法の過去の予測誤差から','選択用のLightGBMの出力'):
        assert text in (p/'method.md').read_text()
    assert yaml.safe_load((p/'lab.yaml').read_text())['status']=='draft'
