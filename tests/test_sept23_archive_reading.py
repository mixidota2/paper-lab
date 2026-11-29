"""Keep the historical source distinct from the reviewed Japanese reading copy."""
from hashlib import sha256
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def test_sept23_original_and_full_reading_copy():
    original = (ROOT/'BATCH-2026-09-23.md').read_bytes()
    reading = (ROOT/'BATCH-2026-09-23-readable.md').read_bytes()
    assert sha256(original).hexdigest() == 'c1cc7a58ba8c77f20f8410be433831d042b8a89931448891947c0444c713a8a5'
    assert sha256(reading).hexdigest() == '428d3f46e7e97094272be5db3e95a61b3481bd10f3bf360fce26dd768f71e3c5'
    assert re.findall(rb'```bash\n.*?\n```', original, re.S) == re.findall(rb'```bash\n.*?\n```', reading, re.S)
    assert b'](BATCH-2026-09-23.md)' in reading
    text = reading.decode()
    ids = ('2609.22747','2609.23718','2609.17391','2609.23877','2609.23677','2607.03362','2609.24559')
    assert all(text.count(x) == 1 for x in ids)
    for value in ('0.8212','元の1/1.98','151件','159件','28の選択状態','36の選択状態'):
        assert value in text
