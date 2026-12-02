from hashlib import sha256
from pathlib import Path
import json

from paper_lab.build import markdown_to_html
from shelf_reader_followup import before_shelf_reader_followup

ROOT = Path(__file__).resolve().parents[1]


def test_new_observation_section_preserves_prior_text_and_evidence_limits():
    receipt = json.loads((ROOT/"tests/layout_observation_receipt.json").read_text())
    path = receipt["path"]
    text = before_shelf_reader_followup(ROOT, path, (ROOT/path).read_bytes()).decode()
    source = receipt["insertion"]
    assert text.count(source) == 1
    prior = text.replace(source, "", 1)
    assert sha256(prior.encode()).hexdigest() == receipt["before"]["sha256"]
    assert sha256(text.encode()).hexdigest() == receipt["after"]["sha256"]
    new, section = markdown_to_html(text), markdown_to_html(source)
    assert new.count('id="store-layout-observation"') == 1
    assert new.replace(section+"\n", "", 1) == markdown_to_html(prior)
    assert section.count('<li>') == 4
    assert all(v in section for v in (
        'https://doi.org/10.1016/j.anzjph.2026.100331',
        'Larson-et-al-exploratory-paths-05.pdf',
        '25人分', '15人分',
        'マイナス7〜プラス33ポイント', '信頼区間ではない', '棚を移した場合の売上は測っていない',
    ))
    treated=(48, 48+30)
    comparison=(45, 45+10)
    assert (treated[0]-comparison[1], treated[1]-comparison[0]) == (-7,33)
