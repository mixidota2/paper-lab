"""Verify two exact guide changes, keeping every earlier receipt in force."""
from hashlib import sha256
import json

PATHS={'guides/shelf-decisions.md','guides/store-layout-fixed-counts.md'}

def comparisons(root):
    rows=json.loads((root/'tests/layout_comparison_receipt.json').read_text())
    assert rows.keys()==PATHS
    return rows

def layout_comparison_hash(root,path,expected,algorithm):
    if path not in PATHS:
        return expected
    row=comparisons(root)[path]
    assert expected==row['before'][algorithm],path
    return row['after'][algorithm]

def before_layout_comparison(root,path,current):
    if path not in PATHS:
        return current
    row=comparisons(root)[path]
    assert sha256(current).hexdigest()==row['after']['sha256'],path
    for a,b in reversed(row['changes']):
        a,b=a.encode(),b.encode()
        assert current.count(b)==1,path
        current=current.replace(b,a,1)
    assert sha256(current).hexdigest()==row['before']['sha256'],path
    return current
