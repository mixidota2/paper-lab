"""Verify two exact guide changes, keeping every earlier receipt in force."""
from hashlib import sha256
import json
from shelf_reader_followup import before_shelf_reader_followup, shelf_reader_followup_hash
from shelf_core_kim_case import before_shelf_core_kim_case, shelf_core_kim_hash

PATHS={'guides/shelf-decisions.md','guides/store-layout-fixed-counts.md'}

def comparisons(root):
    rows=json.loads((root/'tests/layout_comparison_receipt.json').read_text())
    assert rows.keys()==PATHS
    return rows

def observation(root,path):
    row=json.loads((root/'tests/layout_observation_receipt.json').read_text())
    assert row['path']=='guides/store-layout-fixed-counts.md'
    return row if path==row['path'] else None

def layout_comparison_hash(root,path,expected,algorithm):
    if path not in PATHS:
        return expected
    row=comparisons(root)[path]
    assert expected==row['before'][algorithm],path
    middle=row['after'][algorithm]
    extension=observation(root,path)
    if extension is None:
        return shelf_core_kim_hash(root,path,middle,algorithm)
    assert middle==extension['before'][algorithm],path
    return shelf_reader_followup_hash(root,path,extension['after'][algorithm],algorithm)

def before_layout_comparison(root,path,current):
    if path not in PATHS:
        return current
    current=before_shelf_core_kim_case(root,path,current)
    row=comparisons(root)[path]
    extension=observation(root,path)
    if extension is not None:
        current=before_shelf_reader_followup(root,path,current)
        assert sha256(current).hexdigest()==extension['after']['sha256'],path
        insertion=extension['insertion'].encode()
        assert current.count(insertion)==1,path
        current=current.replace(insertion,b'',1)
        assert sha256(current).hexdigest()==extension['before']['sha256'],path
    assert sha256(current).hexdigest()==row['after']['sha256'],path
    for a,b in reversed(row['changes']):
        a,b=a.encode(),b.encode()
        assert current.count(b)==1,path
        current=current.replace(b,a,1)
    assert sha256(current).hexdigest()==row['before']['sha256'],path
    return current
