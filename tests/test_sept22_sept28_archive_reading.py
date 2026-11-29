"""The original archive, commands, and reported testing scope are preserved."""
from hashlib import sha256
from pathlib import Path
import re

import pytest

ROOT=Path(__file__).resolve().parents[1]
CASES=[
    ('22','643f3c7673300a588df403bfbf0f1ecb56ae1229cfa6bf368ddd71c9bd5c9046',
     '50166b0c31d8365d70e95d7f11b69b7bd9df4a3cdf59b590e0d6b3f85dd21ce6',
     ('VARG','Accuracy Is Not Service','AURA','GRACE','ICEGR','EvoPilot','SIDInspector'),
     ('−0.555264','20,330件','38手法','145件','v0.6','v1.0')),
    ('28','5c0db3e1419bed2e462e8149148386f42966b8182dd0c5722497f3c9bb706801',
     'be422e3e6ac4ccd9dece7b33af50f353b9dbbf839f7e61fe5af48be79f77e399',
     ('ReasonCast','SCOPE','OneTrans-V2','Evaluation Choices','Harness-Zero'),
     ('79件','188件','計80','0.01','19手法中2位','25手法中23位')),
]


@pytest.mark.parametrize('day,old_sha,final_sha,names,details',CASES)
def test_archive_and_reading_copy_are_distinct_and_exact(day,old_sha,final_sha,names,details):
    base=f'BATCH-2026-09-{day}'
    original=(ROOT/(base+'.md')).read_bytes()
    rewritten=(ROOT/(base+'-readable.md')).read_bytes()
    assert sha256(original).hexdigest()==old_sha
    assert sha256(rewritten).hexdigest()==final_sha
    assert f']({base}.md)' in rewritten.decode()
    b=rewritten.decode()
    assert tuple(re.findall(r'^\| (.+?) \|',b,re.M)[2:])==names
    assert all(x in b for x in (*details,'Mechanism PARTIAL','Production applicability NOT TESTED'))
    if day=='22':
        assert re.findall(rb'```bash\n.*?\n```',original,re.S)==re.findall(rb'```bash\n.*?\n```',rewritten,re.S)
    else:
        commands=('uv sync --extra dev','uv run papers/<slug>/run.py','uv run pytest -q','uv run paper-lab build',
                  'uv run --with playwright python tests/browser_september28.py')
        assert all(f'`{x}`' in original.decode() and f'`{x}`' in b for x in commands)
