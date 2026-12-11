from pathlib import Path
import pytest
import yaml

from flashvector_author_overview import before_flashvector_author_overview
from paper_lab.build import build

ROOT=Path(__file__).resolve().parents[1]
SLUG='flashvector-unity-serving-stack-agent'


def test_public_and_downloaded_flashvector_summary_distinguish_three_scopes(tmp_path):
    paper=ROOT/'papers'/SLUG
    y=yaml.safe_load((paper/'lab.yaml').read_text())
    prose=y['sections']['overview']
    assert '## 論文の概要\n\n'+prose in (paper/'README.md').read_text()
    for phrase in ('順位付けモデルの一例','2.00倍','別の候補検索モデル','最大30倍','1.10倍',
                   'Model B','250ミリ秒','271ミリ秒','別の比較','論文から分かりません'):
        assert phrase in prose
    assert '広告のクリック率や運用費の変化は報告していません' in prose
    rendered=tmp_path/'site'
    pages=build(root=ROOT,site_dir=rendered)
    assert len(pages)==len(list((ROOT/'papers').glob('*/lab.yaml')))
    html=(rendered/'papers'/f'{SLUG}.html').read_text()
    for fragment in ('#S5.T1','#S5.T4','271ミリ秒'):
        assert fragment in html
    assert (rendered/'downloads'/SLUG/'README.md').read_bytes()==(paper/'README.md').read_bytes()


@pytest.mark.parametrize('filename', ['README.md','lab.yaml'])
def test_flashvector_receipt_does_not_accept_changed_metrics_or_elsewhere(filename):
    path=f'papers/{SLUG}/{filename}'
    raw=(ROOT/path).read_bytes()
    old=before_flashvector_author_overview(ROOT,path,raw)
    assert '271ミリ秒'.encode() not in old
    for drift in (raw.replace('271ミリ秒'.encode(),'251ミリ秒'.encode(),1), raw+b'\n'):
        assert drift!=raw
        with pytest.raises(AssertionError):
            before_flashvector_author_overview(ROOT,path,drift)
