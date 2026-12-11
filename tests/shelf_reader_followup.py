"""Identify the new reader copy without changing prior prose receipts."""
from hashlib import sha1, sha256
import json
from subprocess import check_output
from aisle_entry_search import aisle_entry_search_hash, before_aisle_entry_search
from shelf_joint_exposure import before_shelf_joint_exposure, shelf_joint_exposure_hash

LAYOUT = 'guides/store-layout-fixed-counts.md'
BASE = '2a63f549bf709241c670a509ce73a23aa7654d16'


def identities(raw):
    return {
        'sha256': sha256(raw).hexdigest(),
        'blob': sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest(),
    }


def _entry(root, path):
    row = json.loads((root / 'tests/shelf_reader_followup_receipt.json').read_text())
    assert row['base'] == BASE
    assert row['files'].keys() == {LAYOUT}
    return row['files'][path]


def shelf_reader_followup_hash(root, path, expected, algorithm):
    row = _entry(root, path)
    assert expected == row['before'][algorithm], path
    result = row['after'][algorithm]
    if path == LAYOUT:
        sequence = _sequence(root)
        assert result == sequence['before'][algorithm], path
        greedy = _greedy(root)
        assert sequence['after'][algorithm] == greedy['before'][algorithm], path
        distance = _distance(root)
        assert greedy['after'][algorithm] == distance['before'][algorithm], path
        study = _transform_study(root)
        assert distance['after'][algorithm] == study['before'][algorithm], path
        wrapped = _wrapped_implementation(root)
        assert study['after'][algorithm] == wrapped['before'][algorithm], path
        prior = shelf_joint_exposure_hash(root, path, wrapped['after'][algorithm], algorithm)
        return aisle_entry_search_hash(root, path, prior, algorithm)
    return result


def before_shelf_reader_followup(root, path, raw):
    raw = before_shelf_sequence(root, path, raw)
    row = _entry(root, path)
    assert identities(raw) == row['after'], path
    prior = check_output(['git', 'show', f'{BASE}:{path}'], cwd=root)
    assert identities(prior) == row['before'], path
    return prior


def _sequence(root):
    return json.loads((root / 'tests/shelf_sequence_receipt.json').read_text())


def before_shelf_sequence(root, path, raw):
    if path != LAYOUT:
        return raw
    raw = before_shelf_connected_greedy(root, raw)
    row = _sequence(root)
    assert identities(raw) == row['after'], path
    insertion = row['insertion'].encode()
    assert raw.count(insertion) == 1, path
    prior = raw.replace(insertion, b'', 1)
    assert identities(prior) == row['before'], path
    return prior


def _greedy(root):
    return json.loads((root / 'tests/shelf_connected_greedy_receipt.json').read_text())


def before_shelf_connected_greedy(root, raw):
    raw = before_shelf_distance(root, raw)
    row = _greedy(root)
    assert identities(raw) == row['after']
    insertion = row['insertion'].encode()
    assert raw.count(insertion) == 1
    prior = raw.replace(insertion, b'', 1)
    assert identities(prior) == row['before']
    return prior


def _distance(root):
    receipt = json.loads((root / 'tests/shelf_distance_receipt.json').read_text())
    assert receipt['path'] == LAYOUT
    return receipt


def before_shelf_distance(root, raw):
    raw = before_shelf_transform_study(root, raw)
    row = _distance(root)
    assert identities(raw) == row['after']
    insertion = row['insertion'].encode()
    assert raw.count(insertion) == 1
    prior = raw.replace(insertion, b'', 1)
    assert identities(prior) == row['before']
    return prior


def _transform_study(root):
    receipt = json.loads((root / 'tests/shelf_transform_study_receipt.json').read_text())
    assert receipt['path'] == LAYOUT
    return receipt


def before_shelf_transform_study(root, raw):
    raw = before_shelf_wrapped_implementation(root, raw)
    row = _transform_study(root)
    assert identities(raw) == row['after']
    insertion = row['insertion'].encode()
    assert raw.count(insertion) == 1
    prior = raw.replace(insertion, b'', 1)
    assert identities(prior) == row['before']
    return prior


def _wrapped_implementation(root):
    receipt = json.loads((root / 'tests/shelf_wrapped_implementation_receipt.json').read_text())
    assert receipt['path'] == LAYOUT
    return receipt


def before_shelf_wrapped_implementation(root, raw):
    raw = before_shelf_joint_exposure(root, LAYOUT, before_aisle_entry_search(root, LAYOUT, raw))
    row = _wrapped_implementation(root)
    assert identities(raw) == row['after'], LAYOUT
    insertion = row['insertion'].encode()
    assert raw.count(insertion) == 1, LAYOUT
    prior = raw.replace(insertion, b'', 1)
    assert identities(prior) == row['before'], LAYOUT
    return prior
