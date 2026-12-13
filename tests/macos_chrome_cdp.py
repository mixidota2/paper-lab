"""Existing signed macOS Chrome, minimal direct launch, loopback-only CDP.

No Playwright launch flags, persistent profile, sandbox edits or elevated access.
"""
from contextlib import contextmanager
import ctypes
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import signal
import socket
import stat
import subprocess
import tempfile
import time
from urllib.parse import urlparse

APP = Path('/Applications/Google Chrome.app')
CHROME = APP / 'Contents/MacOS/Google Chrome'


def command(args):
    return subprocess.run(args, text=True, capture_output=True, check=True, timeout=30)


def verify_distribution():
    assert platform.system() == 'Darwin' and os.getuid() != 0
    # Existing administrator-owned /Applications can be group-writable by admin;
    # the application itself must have no group/other-write bits anywhere.
    paths = sorted({APP, *APP.parents, *APP.rglob('*')})
    for path in paths:
        target = path.resolve(strict=True)
        info = target.stat()
        assert info.st_uid in (0, os.getuid()), ('Unexpected owner', str(path))
        assert not info.st_mode & stat.S_IWOTH, ('Other-writable path', str(path))
        if info.st_mode & stat.S_IWGRP:
            assert path == Path('/Applications') and info.st_uid == 0 and info.st_gid == 80, ('Group-writable app path', str(path))
        if path in (APP, CHROME, *APP.parents):
            print('Chrome path:', str(path), 'resolved:', str(target), 'uid/gid:',
                  info.st_uid, info.st_gid, 'mode:', oct(stat.S_IMODE(info.st_mode)), flush=True)
    # Inspect ACLs on bundle contents and parents in bounded argument batches.
    acl_count = 0
    for offset in range(0, len(paths), 100):
        listing = command(['/bin/ls', '-lde', *map(str, paths[offset:offset + 100])]).stdout
        for line in listing.splitlines():
            if re.match(r'\s*\d+:', line):
                acl_count += 1
                # Deny entries preserve protections; unknown allow entries stop.
                assert ' deny ' in line, 'Application ACL grants require review'
    print('Chrome ACL inspection: paths', len(paths), 'deny entries', acl_count, flush=True)
    result = command(['/usr/bin/codesign', '--verify', '--deep', '--strict', '--verbose=2', str(APP)])
    print('Signature verification:', result.stderr.strip(), flush=True)
    signature = command(['/usr/bin/codesign', '-dv', '--verbose=4', str(APP)]).stderr
    identity = [line for line in signature.splitlines() if line.startswith(('Identifier=', 'Authority=', 'TeamIdentifier='))]
    print('Signature identity:', json.dumps(identity), flush=True)
    assert 'Identifier=com.google.Chrome' in identity
    assert any(line.startswith('Authority=Developer ID Application: Google LLC (') for line in identity)
    command(['/usr/bin/codesign', '--verify', '-R=anchor apple generic', str(APP)])
    print('Chrome version:', command([str(CHROME), '--version']).stdout.strip(), flush=True)
    print('Chrome executable sha256:', hashlib.sha256(CHROME.read_bytes()).hexdigest(), flush=True)


def verify_socket(pid, port):
    result = command(['/usr/sbin/lsof', '-nP', '-a', '-p', str(pid), '-iTCP', '-sTCP:LISTEN', '-Fn'])
    endpoints = [line[1:] for line in result.stdout.splitlines() if line.startswith('n')]
    assert endpoints == [f'127.0.0.1:{port}'], ('Unexpected listening sockets', endpoints)
    print('Verified CDP listener:', pid, endpoints, flush=True)


def connect_checked_cdp(pw):
    endpoint = os.environ['LAB_CDP_URL']
    url = urlparse(endpoint)
    assert url.scheme == 'http' and url.hostname == '127.0.0.1' and url.port
    verify_socket(int(os.environ['LAB_CHROME_PID']), url.port)
    browser = pw.chromium.connect_over_cdp(endpoint, no_defaults=True, is_local=True, timeout=15000)
    print('Connected engine: macOS Google Chrome', browser.version, 'CDP/no_defaults=True', flush=True)
    return browser


def _renderer_pids(browser):
    session = browser.new_browser_cdp_session()
    try:
        processes = session.send('SystemInfo.getProcessInfo')['processInfo']
    finally:
        session.detach()
    return [int(process['id']) for process in processes if process['type'] == 'renderer']


class _RendererExited(Exception):
    pass


def _confirm_renderer_alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError as exc:
        # If Chrome was between renderer lifetimes, this snapshot is stale.
        # Do not retry permission errors or reinterpret any test result.
        raise _RendererExited(pid) from exc


def _verify_renderer(pid, check):
    _confirm_renderer_alive(pid)
    identity = command(['/bin/ps', '-p', str(pid), '-o', 'uid=,comm=']).stdout.strip()
    assert identity.split(maxsplit=1)[0] == str(os.getuid()), identity
    # Chromium supports both signed renderer helpers (crrev.com/c/7970768).
    executable = identity.split(maxsplit=1)[1]
    prefix = str(APP / 'Contents/Frameworks/Google Chrome Framework.framework/Versions')
    assert re.fullmatch(
        re.escape(prefix) + r'/[0-9]+(?:\.[0-9]+){3}/Helpers/'
        r'(Google Chrome Helper \((?:Aperitif )?Renderer\))'
        r'\.app/Contents/MacOS/\1', executable), identity
    ctypes.set_errno(0)
    result = check(pid, None, 0)
    print('Renderer Seatbelt:', pid, result, 'errno:', ctypes.get_errno(), flush=True)
    assert result == 1, 'Renderer sandbox is not confirmed'
    _confirm_renderer_alive(pid)


def verify_seatbelt(browser):
    library = ctypes.CDLL('/usr/lib/libsandbox.1.dylib', use_errno=True)
    check = library.sandbox_check
    check.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int)
    check.restype = ctypes.c_int
    for attempt in range(1, 4):
        renderers = _renderer_pids(browser)
        assert renderers, 'No renderer process observed'
        try:
            for pid in renderers:
                _verify_renderer(pid, check)
        except _RendererExited as exc:
            if attempt == 3:
                raise AssertionError(
                    'Could not verify a complete renderer snapshot after 3 attempts'
                ) from exc
            print('Renderer PID disappeared; retry full snapshot:', exc.args[0], flush=True)
        else:
            return


def wait_for_active_port(active, process, deadline):
    while True:
        assert process.poll() is None, 'Chrome exited before creating its temporary CDP endpoint'
        assert time.monotonic() < deadline, 'Temporary CDP endpoint not observed'
        try:
            first, newline, _ = active.read_bytes().partition(b'\n')
        except FileNotFoundError:
            # Chrome has not created the file yet.
            pass
        else:
            if newline:
                assert re.fullmatch(rb'[0-9]{1,5}', first), 'Invalid Chrome CDP port line'
                port = int(first)
                assert 0 < port <= 65535, 'Invalid Chrome CDP port'
                return port
            # Chrome can create the file before writing a complete line.
        time.sleep(.1)


@contextmanager
def chrome_process():
    verify_distribution()
    process = None
    port = None
    with tempfile.TemporaryDirectory(prefix='paper-lab-chrome-') as directory:
        profile = Path(directory) / 'profile'
        profile.mkdir(mode=0o700)
        stderr_path = Path(directory) / 'chrome-stderr.txt'
        args = [str(CHROME), '--headless', '--remote-debugging-address=127.0.0.1',
                '--remote-debugging-port=0', f'--user-data-dir={profile}',
                '--no-first-run', '--no-default-browser-check', 'about:blank']
        print('Direct Chrome argv:', json.dumps(args), flush=True)
        try:
            with stderr_path.open('w') as stderr:
                process = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=stderr, start_new_session=True)
                active = profile / 'DevToolsActivePort'
                port = wait_for_active_port(active, process, time.monotonic() + 30)
                verify_socket(process.pid, port)  # No CDP client before socket verification.
                yield f'http://127.0.0.1:{port}', process.pid
        finally:
            if process is not None:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait(timeout=5)
                if port is not None:
                    with socket.socket() as probe:
                        probe.settimeout(1)
                        assert probe.connect_ex(('127.0.0.1', port)) != 0, 'Temporary CDP listener remains open'
                print('Chrome process group ended; CDP listener closed', flush=True)
    assert not Path(directory).exists()
    print('Temporary Chrome profile removed', flush=True)
