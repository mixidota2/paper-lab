"""Translate exact revisions from the Gryphon-v2 and Sona comparison."""
import hashlib
import json


def identities(raw):
    return {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "blob": hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest(),
    }


def row_for(root, path):
    if not path.startswith(("papers/gryphon-v2-cascade/", "papers/sona-yandex-music/")):
        return None
    return json.loads((root / "tests/music_experiment_overlap.json").read_text()).get(path)


def before_overlap(root, path, raw):
    row = row_for(root, path)
    if row is None:
        return raw
    assert identities(raw) == row["after"], path
    new = row["new"].encode()
    assert raw.count(new) == 1, path
    previous = raw.replace(new, row["old"].encode(), 1)
    assert identities(previous) == row["before"], path
    return previous


def overlap_hash(root, path, expected, algorithm):
    row = row_for(root, path)
    if row is None:
        return expected
    assert expected == row["before"][algorithm], path
    return row["after"][algorithm]
