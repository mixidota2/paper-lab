"""Chrome may create DevToolsActivePort before it writes the port."""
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
