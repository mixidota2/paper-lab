from pathlib import Path
import pytest
import yaml

from featurearc_article_scope import SLUG, ids
from featurearc_remaining_prose import PATHS, before_remaining, remaining_hash

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('path', sorted(PATHS))
def test_receipt_rejects_unknown_bytes(path):
    data = (ROOT / path).read_bytes()
    old = before_remaining(ROOT,path,data)
    assert data != old
    for alg, digest in ids(old).items():
        assert remaining_hash(ROOT,path,digest,alg) == ids(data)[alg]
    with pytest.raises(AssertionError):
        before_remaining(ROOT,path,data+b'\n')


def test_author_overview_and_generated_explorer_logic_unmodified():
    p = f'papers/{SLUG}/lab.yaml'
    raw = (ROOT/p).read_bytes()
    old, new = map(yaml.safe_load, (before_remaining(ROOT,p,raw),raw))
    assert old['sections']['overview'] == new['sections']['overview']
    assert old['teaching_figures'] == new['teaching_figures']
    for f, marker in [('experiment.md', b'<section id="arc-toy"'), ('render.py', b'<section id="arc-toy"')]:
        p = f'papers/{SLUG}/{f}'
        raw = (ROOT/p).read_bytes()
        old = before_remaining(ROOT,p,raw)
        assert old.split(marker,1)[1] == raw.split(marker,1)[1]
        if f == 'render.py':
            assert old.split(b"    return '## ",1)[0] == raw.split(b"    return '## ",1)[0]
