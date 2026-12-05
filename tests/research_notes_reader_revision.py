"""Preserve the prior reviewed copies of two reader-facing research notes."""

import hashlib
import json

README = 'research-data/README.md'
SHELF = 'research-data/shelf/shelf-allocation-evidence-2026-10-29.md'

RESEARCH_QUESTIONS_OLD = '| 調査担当者が当時立てた問い | [2026年10月8日時点の8つの問いと根拠](research-questions-2026-10-08.md) |'.encode()
RESEARCH_QUESTIONS_NEW = '| 調査担当者が当時立てた問い | [2026年10月8日時点の8つの問いと根拠](research-questions-2026-10-08-readable.md)。何を調べ、何がまだ分からなかったかを整理しました。[当時の記録](research-questions-2026-10-08.md)も残しています。 |'.encode()


def identity(data, algorithm):
    if algorithm == 'sha256':
        return hashlib.sha256(data).hexdigest()
    assert algorithm == 'blob'
    return hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()


def revisions(root):
    return json.loads((root / 'tests/research_notes_reader_revision.json').read_text())


def research_notes_reader_hash(root, path, expected, algorithm='sha256'):
    if path not in {README, SHELF}:
        return expected
    row = revisions(root)[path]
    assert expected == row['before'][algorithm], path
    if path == README:
        current = (root / path).read_bytes()
        before_research_questions_link(root, before_batch_index(root, current))
        return identity(current, algorithm)
    rewrite = row['full_rewrite']
    assert rewrite['prior'] == row['after'], path
    return rewrite['after'][algorithm]


def before_research_questions_link(root, current):
    assert current.count(RESEARCH_QUESTIONS_NEW) == 1, README
    prior = current.replace(RESEARCH_QUESTIONS_NEW, RESEARCH_QUESTIONS_OLD, 1)
    assert identity(prior, 'sha256') == revisions(root)[README]['after']['sha256'], README
    return prior


def before_research_notes_reader(root, path, current):
    row = revisions(root)[path]
    assert identity(current, 'sha256') == row['after']['sha256'], path
    new = row['new'].encode()
    assert current.count(new) == 1, path
    prior = current.replace(new, row['old'].encode())
    assert identity(prior, 'sha256') == row['before']['sha256'], path
    return prior



def before_batch_index(root, current):
    row = json.loads((root / 'tests/research_data_batch_index.json').read_text())
    assert row['path'] == README
    assert identity(current, 'sha256') == row['after']['sha256'], README
    marker = row['marker'].encode()
    inserted = row['addition'].encode() + marker
    assert current.count(inserted) == 1, README
    prior = current.replace(inserted, marker, 1)
    assert identity(prior, 'sha256') == row['before']['sha256'], README
    return prior
