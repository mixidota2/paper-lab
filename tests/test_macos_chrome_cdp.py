"""Chrome launch and renderer confirmation tests."""
from pathlib import Path
from types import SimpleNamespace

import pytest

import macos_chrome_cdp as cdp


def test_chrome_waits_for_complete_port_line(monkeypatch):
    verified = []
    state = {}
    fake_process = SimpleNamespace(pid=21002, poll=lambda: None, wait=lambda timeout: 0)

    def popen(argv, **_):
        profile = next(a.partition('=')[2] for a in argv if a.startswith('--user-data-dir='))
        state['active'] = Path(profile) / 'DevToolsActivePort'
        state['active'].touch()
        return fake_process

    writes = iter([b'432', b'43210\n/devtools/browser/example'])
    sleeps = []

    def sleep(seconds):
        sleeps.append(seconds)
        assert not verified
        state['active'].write_bytes(next(writes))

    monkeypatch.setattr(cdp, 'verify_distribution', lambda: None)
    monkeypatch.setattr(cdp, 'verify_socket', lambda pid, port: verified.append((pid, port)))
    monkeypatch.setattr(cdp.subprocess, 'Popen', popen)
    monkeypatch.setattr(cdp.time, 'sleep', sleep)
    monkeypatch.setattr(cdp.os, 'killpg', lambda *_: None)
    probe = SimpleNamespace(settimeout=lambda *_: None, connect_ex=lambda *_: 1)

    class Socket:
        def __enter__(self):
            return probe

        def __exit__(self, *_):
            return False

    monkeypatch.setattr(cdp.socket, 'socket', Socket)

    with cdp.chrome_process() as endpoint:
        assert endpoint == ('http://127.0.0.1:43210', 21002)
        assert verified == [(21002, 43210)]
        assert sleeps == [.1, .1]
    assert not state['active'].exists()


@pytest.mark.parametrize('line', [b'0\n', b'65536\n', b'\n', b' 10\n', b'123abc\n'])
def test_completed_invalid_port_does_not_connect(tmp_path, line):
    p = tmp_path / 'DevToolsActivePort'
    p.write_bytes(line)
    process = SimpleNamespace(poll=lambda: None)
    with pytest.raises(AssertionError, match='Invalid Chrome CDP port'):
        cdp.wait_for_active_port(p, process, cdp.time.monotonic() + 30)


def test_wait_respects_deadline_and_process_exit(tmp_path, monkeypatch):
    p = tmp_path / 'DevToolsActivePort'
    times = iter([0, .1])
    monkeypatch.setattr(cdp.time, 'monotonic', lambda: next(times))
    sleeps = []
    monkeypatch.setattr(cdp.time, 'sleep', sleeps.append)
    with pytest.raises(AssertionError, match='Temporary CDP endpoint not observed'):
        cdp.wait_for_active_port(p, SimpleNamespace(poll=lambda: None), .1)
    assert sleeps == [.1]
    with pytest.raises(AssertionError, match='Chrome exited'):
        cdp.wait_for_active_port(p, SimpleNamespace(poll=lambda: 0), 30)


@pytest.fixture
def seatbelt(monkeypatch):
    def setup(snapshots, kills, results=None):
        snapshots = iter(snapshots)
        outcomes = iter(kills)
        results = results or {}
        state = SimpleNamespace(snapshots=[], detached=[], liveness=[], checked=[])
        helper = 'Google Chrome Helper (Renderer)'
        executable = (cdp.APP / 'Contents/Frameworks/Google Chrome Framework.framework'
                      / 'Versions/158.0.8127.37/Helpers' / (helper + '.app')
                      / 'Contents/MacOS' / helper)

        def process_info(method):
            assert method == 'SystemInfo.getProcessInfo'
            snapshot = next(snapshots)
            state.snapshots.append(snapshot)
            return {'processInfo': [
                {'type': 'browser', 'id': 1000},
                *({'type': 'renderer', 'id': pid} for pid in snapshot),
            ]}

        def detach():
            state.detached.append(True)

        def kill(pid, signal):
            assert signal == 0
            state.liveness.append(pid)
            expected_pid, failure = next(outcomes)
            assert pid == expected_pid
            if failure:
                raise failure

        def check(pid, operation, flags):
            assert operation is None and flags == 0
            state.checked.append(pid)
            return results.get(pid, 1)

        monkeypatch.setattr(cdp.os, 'getuid', lambda: 501)
        monkeypatch.setattr(cdp.os, 'kill', kill)
        monkeypatch.setattr(cdp, 'command', lambda _: SimpleNamespace(stdout=f'501 {executable}'))
        monkeypatch.setattr(cdp.ctypes, 'CDLL', lambda *_, **__: SimpleNamespace(sandbox_check=check))
        session = SimpleNamespace(send=process_info, detach=detach)
        browser = SimpleNamespace(new_browser_cdp_session=lambda: session)
        return browser, state
    return setup


def test_renderer_disappearing_before_liveness_check_retries_all_renderers(seatbelt):
    browser, state = seatbelt([[11, 12], [11, 13]], [
        (11, None), (11, None), (12, ProcessLookupError()),
        (11, None), (11, None), (13, None), (13, None),
    ])
    cdp.verify_seatbelt(browser)
    assert state.snapshots == [[11, 12], [11, 13]]
    assert state.detached == [True, True]
    assert state.checked == [11, 11, 13]
    assert state.liveness == [11, 11, 12, 11, 11, 13, 13]


def test_positive_result_from_renderer_that_exited_is_not_success(seatbelt):
    browser, state = seatbelt([[11], [12]], [
        (11, None), (11, ProcessLookupError()), (12, None), (12, None),
    ])
    cdp.verify_seatbelt(browser)
    assert state.checked == [11, 12]
    assert state.snapshots == [[11], [12]]


@pytest.mark.parametrize('sandbox_result', [0, -1])
def test_replacement_renderer_must_still_have_positive_proof(seatbelt, sandbox_result):
    browser, state = seatbelt([[11], [12]], [
        (11, ProcessLookupError()), (12, None),
    ], {12: sandbox_result})
    with pytest.raises(AssertionError, match='Renderer sandbox is not confirmed'):
        cdp.verify_seatbelt(browser)
    assert state.checked == [12]


def test_empty_retry_snapshot_does_not_pass_based_on_disappeared_renderer(seatbelt):
    browser, state = seatbelt([[11], []], [
        (11, None), (11, ProcessLookupError()),
    ])
    with pytest.raises(AssertionError, match='No renderer process observed'):
        cdp.verify_seatbelt(browser)
    assert state.checked == [11]


def test_renderer_disappearance_retries_are_bounded(seatbelt):
    browser, state = seatbelt([[11], [12], [13]], [
        (11, ProcessLookupError()), (12, ProcessLookupError()), (13, ProcessLookupError()),
    ])
    with pytest.raises(AssertionError, match='complete renderer snapshot after 3 attempts'):
        cdp.verify_seatbelt(browser)
    assert state.snapshots == [[11], [12], [13]]
    assert state.checked == []


def test_renderer_liveness_permission_denial_is_not_retried(seatbelt):
    browser, state = seatbelt([[11]], [(11, PermissionError())])
    with pytest.raises(PermissionError):
        cdp.verify_seatbelt(browser)
    assert state.snapshots == [[11]]
    assert state.checked == []
