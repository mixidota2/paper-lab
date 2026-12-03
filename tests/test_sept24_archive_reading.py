"""Keep the historical record and make the new standalone reading copy checkable."""
from hashlib import sha256
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BATCH = 'BATCH-2026-09-24'


def test_historical_record_is_unchanged_and_original_commands_are_retained():
    prior = (ROOT / (BATCH + '.md')).read_bytes()
    current = (ROOT / (BATCH + '-readable.md')).read_bytes()
    assert sha256(prior).hexdigest() == '08b9e0361586572de3ddff65c15963322ddabd5bcba935a90a34ecff1983fbc9'
    assert current != prior and f']({BATCH}.md)' in current.decode()
    assert re.findall(rb'```sh\n(.*?)```', prior, re.S) == re.findall(rb'```sh\n(.*?)```', current, re.S)
    assert all(bytes(token, 'utf-8') in current for token in ('170件', '計112状態', '25対象', '当時の再実行'))


def test_all_five_links_point_to_existing_labs_and_the_reader_can_distinguish_outcomes():
    text = (ROOT / (BATCH + '-readable.md')).read_text()
    slugs = re.findall(r'https://mixidota2\.github\.io/paper-lab/papers/([^.)]+)\.html', text)
    assert slugs == [
        'spotify-incremental-recommendation-causal', 'pinterest-causal-retrieval-shopping',
        'swe-serve-inference-serving-agents', 'sam-d2q-aliexpress-doc2query',
        'igpo-huawei-inventory-grounded-search',
    ]
    assert all((ROOT / 'papers' / slug / 'lab.yaml').is_file() for slug in slugs)
    for row, terms in [
        ('Spotify', ('7.1%', '0.37%', '有意ではありません')),
        ('Pinterest', ('64.4%', '64.6%', '約40%', '最大85%', '別です')),
        ('SWE-Serve', ('19課題', '627件', '45.9%', '69.4%', '再実行による改善ではありません')),
        ('AliExpress', ('4%', '21日間', '2.27%', '0.53%', '3.38%')),
        ('Huawei', ('14日間', '相対で3.17%', '相対で38.9%', '集団が異なります')),
    ]:
        line = next(line for line in text.splitlines() if line.startswith('| [' + row))
        assert all(x in line for x in terms)
    assert 'Labが人工例で確かめたこと' in text
    assert 'Production applicability NOT TESTED' in text
