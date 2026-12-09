"""Reverse the two reviewed facing-case insertions without accepting unrelated edits."""
import hashlib
import json

PATH = 'guides/shelf-decisions.md'


def receipt(root):
    return json.loads((root/'tests/shelf_core_kim_case.json').read_text())


def shelf_core_kim_hash(root,path,expected,algorithm):
    if path != PATH:
        return expected
    row = receipt(root)
    assert expected == row['before'][algorithm],path
    return row['after'][algorithm]


def before_shelf_core_kim_case(root,path,current):
    if path != PATH:
        return current
    row = receipt(root)
    assert hashlib.sha256(current).hexdigest() == row['after']['sha256'],path
    prior = current
    for inserted in reversed(row['insertions']):
        inserted = inserted.encode()
        assert prior.count(inserted) == 1,path
        prior = prior.replace(inserted,b'',1)
    assert hashlib.sha256(prior).hexdigest() == row['before']['sha256'],path
    return prior
