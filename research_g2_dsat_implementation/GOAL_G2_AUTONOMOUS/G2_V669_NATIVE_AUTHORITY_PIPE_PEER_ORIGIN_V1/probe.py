"""Measure which process Windows attributes to an owned client pipe endpoint."""

import argparse
import base64
from contextlib import ExitStack
import ctypes as ct
from ctypes import wintypes as w
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid
import _winapi


HERE = Path(__file__).resolve().parent
INVALID = ct.c_void_p(-1).value
WAIT_TIMEOUT = 258
ERROR_PIPE_CONNECTED = 535
ERROR_PIPE_LISTENING = 536
PIPE_ACCESS_DUPLEX_FIRST_INSTANCE = 3 | 0x80000
PIPE_NOWAIT_REJECT_REMOTE = 1 | 8
kernel = ct.WinDLL(r'C:\Windows\System32\kernel32.dll', use_last_error=True)


def bind(name, restype, *arguments):
    function = getattr(kernel, name)
    function.argtypes = arguments
    function.restype = restype
    return function


create_pipe = bind('CreateNamedPipeW', w.HANDLE, w.LPCWSTR, w.DWORD, w.DWORD,
                   w.DWORD, w.DWORD, w.DWORD, w.DWORD, ct.c_void_p)
connect_pipe = bind('ConnectNamedPipe', w.BOOL, w.HANDLE, ct.c_void_p)
get_client_pid = bind('GetNamedPipeClientProcessId', w.BOOL, w.HANDLE, ct.POINTER(w.DWORD))
get_server_pid = bind('GetNamedPipeServerProcessId', w.BOOL, w.HANDLE, ct.POINTER(w.DWORD))
get_pid = bind('GetProcessId', w.DWORD, w.HANDLE)
get_times = bind('GetProcessTimes', w.BOOL, w.HANDLE, *([ct.POINTER(w.FILETIME)] * 4))
in_job = bind('IsProcessInJob', w.BOOL, w.HANDLE, w.HANDLE, ct.POINTER(w.BOOL))
peek_pipe = bind('PeekNamedPipe', w.BOOL, w.HANDLE, ct.c_void_p, w.DWORD,
                 ct.c_void_p, ct.POINTER(w.DWORD), ct.c_void_p)


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def win(ok, issue):
    if not ok:
        raise ct.WinError(ct.get_last_error(), issue)


def peer_pid(query, handle):
    value = w.DWORD()
    win(query(handle, ct.byref(value)), query.__name__)
    require(value.value > 0, 'MISSING_PIPE_PEER_PID')
    return value.value


def process_times(handle):
    created, exited, cpu_kernel, cpu_user = [w.FILETIME() for _ in range(4)]
    win(get_times(handle, ct.byref(created), ct.byref(exited), ct.byref(cpu_kernel),
                  ct.byref(cpu_user)), 'GetProcessTimes')
    return tuple(str(item.dwHighDateTime << 32 | item.dwLowDateTime) for item in (created, exited))


def open_client(name):
    return _winapi.CreateFile(name, 0xc0000000, 0, 0, 3, 0, 0)


def child(mode, value):
    client = int(value) if mode == 'inherited' else open_client(value)
    try:
        server_pid = peer_pid(get_server_pid, client)
        require(_winapi.WriteFile(client, b'R') == (1, 0), 'FIXTURE_READY_BYTE')
        require(sys.stdin.buffer.read(1) == b'X', 'FIXTURE_RELEASE_BYTE')
    finally:
        _winapi.CloseHandle(client)
    print(json.dumps({'pid': get_pid(_winapi.GetCurrentProcess()), 'server_pid': server_pid,
                      'client_close_returned': True}), flush=True)


def wait_pipe(server, child_process, *, connecting):
    deadline = time.monotonic() + 6
    while time.monotonic() < deadline:
        if connecting:
            if connect_pipe(server, None):
                return
            error = ct.get_last_error()
            if error == ERROR_PIPE_CONNECTED:
                return
            if error != ERROR_PIPE_LISTENING:
                raise ct.WinError(error, 'ConnectNamedPipe')
        else:
            available = w.DWORD()
            win(peek_pipe(server, None, 0, None, ct.byref(available), None), 'PeekNamedPipe')
            if available.value:
                require(_winapi.ReadFile(server, 1) == (b'R', 0), 'UNEXPECTED_FIXTURE_PACKET')
                return
        if child_process is not None:
            require(child_process.poll() is None, 'FIXTURE_CHILD_EXITED_EARLY')
        time.sleep(0.01)
    raise TimeoutError('FIXTURE_PIPE_PHASE_TIMEOUT')


def case(mode):
    name = r'\\.\pipe\g2-owned-peer-origin-' + uuid.uuid4().hex
    parent_handle = _winapi.GetCurrentProcess()
    parent_pid = get_pid(parent_handle)
    startup = None
    before_handoff = None
    with ExitStack() as held:
        server = create_pipe(name, PIPE_ACCESS_DUPLEX_FIRST_INSTANCE, PIPE_NOWAIT_REJECT_REMOTE,
                             1, 4096, 4096, 1000, None)
        win(server and server != INVALID, 'CreateNamedPipeW')
        held.callback(_winapi.CloseHandle, server)
        with ExitStack() as launch_copies:
            if mode == 'inherited':
                original = open_client(name)
                launch_copies.callback(_winapi.CloseHandle, original)
                wait_pipe(server, None, connecting=True)
                before_handoff = peer_pid(get_client_pid, server)
                copy = _winapi.DuplicateHandle(parent_handle, original, parent_handle, 0, True, 2)
                launch_copies.callback(_winapi.CloseHandle, copy)
                startup = subprocess.STARTUPINFO(lpAttributeList={'handle_list': [copy]})
                argument = str(copy)
            else:
                argument = name
            process = subprocess.Popen([sys.executable, '-I', '-S', '-B', '-X', 'utf8', str(Path(__file__)),
                                        '--child', mode, argument],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       startupinfo=startup, close_fds=True, creationflags=8)
        with process:
            try:
                if mode == 'child_opened':
                    wait_pipe(server, process, connecting=True)
                wait_pipe(server, process, connecting=False)
                original_process = int(process._handle)
                verified_pid = get_pid(original_process)
                created, live_exit = process_times(original_process)
                job = w.BOOL()
                win(in_job(original_process, None, ct.byref(job)), 'IsProcessInJob')
                require(verified_pid == process.pid != parent_pid and live_exit == '0'
                        and _winapi.WaitForSingleObject(original_process, 0) == WAIT_TIMEOUT,
                        'FIXTURE_CHILD_NOT_LIVE_ON_ORIGINAL_HANDLE')
                during_child = peer_pid(get_client_pid, server)
                stdout, stderr = process.communicate(input=b'X', timeout=6)
                final_created, exited = process_times(original_process)
                require(final_created == created and exited != '0' and get_pid(original_process) == verified_pid
                        and _winapi.WaitForSingleObject(original_process, 0) == 0 and process.returncode == 0,
                        'FIXTURE_CHILD_ORIGINAL_TERMINAL')
                require(0 < len(stdout) <= 1024 and not stderr, 'FIXTURE_CHILD_STREAMS')
                output = json.loads(stdout)
                require(output == {'pid': verified_pid, 'server_pid': parent_pid, 'client_close_returned': True},
                        'FIXTURE_CHILD_OR_SERVER_IDENTITY')
                require(before_handoff in (None, parent_pid), 'PRE_HANDOFF_PEER_IDENTITY')
                expected = parent_pid if mode == 'inherited' else verified_pid
                return {'case': mode, 'creator_pid': parent_pid, 'child_pid': verified_pid,
                        'client_pid_before_handoff': before_handoff, 'client_pid_while_child_live': during_child,
                        'in_job': bool(job.value), 'child_created': created, 'child_exited': exited,
                        'child_observed_server_pid': output['server_pid'], 'client_close_returned': True,
                        'stdout_base64': base64.b64encode(stdout).decode('ascii'), 'stdout_eof': True,
                        'stderr_bytes': 0, 'stderr_eof': True, 'original_exit': process.returncode,
                        'matches_prediction': during_child == expected, 'child_matches_server_client_pid': during_child == verified_pid}
            except BaseException:
                if process.poll() is None:
                    process.kill()
                    process.communicate(timeout=6)
                raise
            finally:
                process._handle.Close()


def save(name, data):
    with (HERE / name).open('x', encoding='utf-8', newline='\n') as output:
        json.dump(data, output, ensure_ascii=False, indent=2)
        output.write('\n')


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--child', nargs=2)
    args = parser.parse_args()
    if args.child:
        require(args.child[0] in ('inherited', 'child_opened'), 'FIXTURE_CHILD_MODE')
        child(*args.child)
        return 0
    source = Path(__file__).read_bytes()
    result = {'schema': 'g2-v669-owned-authority-pipe-peer-origin/1', 'state': 'UNKNOWN_NO_RETRY',
              'source_bytes': len(source), 'source_sha256': sha256(source).hexdigest(),
              'formal_native_starts': 0, 'formal_native_remaining': 1, 'cases': []}
    save('probe.intent.json', {'schema': result['schema'], 'source_sha256': result['source_sha256'],
                               'fixed_cases': ['inherited', 'child_opened'], 'formal_native_starts': 0})
    try:
        for mode in ('inherited', 'child_opened'):
            result['cases'].append(case(mode))
        if all(row['matches_prediction'] for row in result['cases']):
            result['state'] = 'CLIENT_PID_STAYS_WITH_ORIGINAL_CONNECTION'
        else:
            result['state'] = 'PREDICTION_FALSIFIED'
    except Exception as error:
        result['issue'] = {'type': type(error).__name__, 'message': str(error)[:256]}
    save('probe.actual.json', result)
    print(json.dumps({'state': result['state'], 'completed_cases': len(result['cases'])}, ensure_ascii=False))
    return 2 if result['state'] == 'UNKNOWN_NO_RETRY' else 0


if __name__ == '__main__':
    raise SystemExit(main())
