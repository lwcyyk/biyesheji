"""Record V577's retained state and reproduce one source guard rejection without dispatch."""
import ast
import ctypes as ct
from ctypes import wintypes as wt
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PACKAGE = BASE / 'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1'
ATTEMPT = BASE / 'G2_NATIVE_FORMAL_ATTEMPT_577'
WITNESS = Path(r'D:\G2-CC02-FormalHostCode-V1\g2_private_observer_entry_v577.exit.json')


def read_record(path, cap):
    with path.open('rb', buffering=0) as handle:
        raw = handle.read(cap + 1)
    if len(raw) > cap:
        raise ValueError(f'Record exceeds its read cap: {path.name}')
    return raw, {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def query_process(pid, expected_created=None):
    kernel = ct.WinDLL('kernel32', use_last_error=True)

    def bind(name, argtypes, restype):
        function = getattr(kernel, name)
        function.argtypes = argtypes
        function.restype = restype
        return function

    open_process = bind('OpenProcess', [wt.DWORD, wt.BOOL, wt.DWORD], wt.HANDLE)
    close = bind('CloseHandle', [wt.HANDLE], wt.BOOL)
    get_pid = bind('GetProcessId', [wt.HANDLE], wt.DWORD)
    get_times = bind('GetProcessTimes', [wt.HANDLE] + [ct.POINTER(wt.FILETIME)] * 4, wt.BOOL)
    get_image = bind('QueryFullProcessImageNameW', [wt.HANDLE, wt.DWORD, wt.LPWSTR, ct.POINTER(wt.DWORD)], wt.BOOL)
    wait = bind('WaitForSingleObject', [wt.HANDLE, wt.DWORD], wt.DWORD)

    def filetime(value):
        return str((value.dwHighDateTime << 32) | value.dwLowDateTime)

    result = {'pid': pid, 'expected_created': expected_created}
    handle = open_process(0x101000, False, pid)
    if not handle:
        return {**result, 'open_winerror': ct.get_last_error(), 'terminal': 'UNKNOWN'}
    try:
        times = [wt.FILETIME() for _ in range(4)]
        if not get_times(handle, *(ct.byref(value) for value in times)):
            raise ct.WinError(ct.get_last_error())
        actual_pid = get_pid(handle)
        created, exited = map(filetime, times[:2])
        buffer = ct.create_unicode_buffer(1024)
        size = wt.DWORD(len(buffer))
        if not get_image(handle, 0, buffer, ct.byref(size)):
            raise ct.WinError(ct.get_last_error())
        wait_result = wait(handle, 0)
        terminal = {0: 'SIGNALED', 258: 'STILL_LIVE'}.get(wait_result, 'UNKNOWN')
        result.update(actual_pid=actual_pid, created=created, exited=exited, image=buffer.value,
                      wait_result=wait_result, terminal=terminal,
                      same_recorded_instance=(actual_pid == pid and created == expected_created)
                      if expected_created is not None else None)
    except OSError as error:
        result.update(query_winerror=error.winerror, terminal='UNKNOWN')
    finally:
        result['query_handle_close_returned'] = bool(close(handle))
    return result


def codec_control():
    driver, driver_ref = read_record(PACKAGE / 'observer_driver.frozen.v4.py', 15785)
    if driver_ref['sha256'] != 'fae5f81ff71476df6ea79617af1a990c1c6e6eb970cd7280f659203dcbadeb02':
        raise ValueError('Frozen driver digest changed')
    inputs_raw, inputs_ref = read_record(PACKAGE / 'inputs.frozen.v4.json', 51067)
    if inputs_ref['sha256'] != 'be63bb6bcadcc8253a7228c49d3cc990bdde31055c452c1a9b54086f0b8a11d0':
        raise ValueError('Frozen inputs digest changed')
    inputs = json.loads(inputs_raw)
    tree = ast.parse(driver, filename=driver_ref['path'])
    hooks = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == '_source_event']
    if len(hooks) != 1:
        raise ValueError('Expected one frozen source hook')
    hook_body = ast.Module(body=hooks, type_ignores=[])
    rejected = []
    permitted = []
    scope = {'_unknown_code_paths': rejected, '_code_open_events': permitted,
             '_code_suffixes': ('.py', '.pyc', '.pyd', '.dll', '.exe'),
             '_allowed_code': {row['path'].replace('/', '\\').casefold()
                               for row in inputs['runtime_sources'] + inputs['observer_source_records']},
             '_dynamic_compile': []}
    exec(compile(hook_body, driver_ref['path'], 'exec'), scope)
    preloaded = 'encodings.utf_16_le' in sys.modules
    armed = True

    def callback(event, args):
        if armed:
            scope['_source_event'](event, args)

    sys.addaudithook(callback)
    issue = None
    try:
        'fixed Windows command width control'.encode('utf-16-le')
    except RuntimeError as error:
        issue = str(error)
    finally:
        armed = False
    return {'scope': 'isolated codec operation and extracted frozen source guard only',
            'driver': driver_ref, 'inputs': inputs_ref, 'codec_preloaded': preloaded,
            'issue': issue, 'rejected_paths': rejected, 'allowed_code_open_events': permitted,
            'reproduced': issue == 'UNLEASED_CODE_OPEN' and bool(rejected),
            'actual_attempt_rejected_path': 'UNKNOWN', 'subject_process_starts': 0}


def main():
    records = {}
    contents = {}
    for label, path, cap in (
        ('outer_intent', PACKAGE / 'host.outer.intent.json', 4096),
        ('manager_unknown', ATTEMPT / 'management.unknown.json', 8192),
        ('observer_unknown', ATTEMPT / 'unknown_retained.json', 4096),
        ('issuer_intent', ATTEMPT / 'create_intent.json', 16384),
    ):
        raw, records[label] = read_record(path, cap)
        contents[label] = json.loads(raw)

    outer = contents['outer_intent']
    manager = contents['manager_unknown']
    inner = contents['observer_unknown']
    if (outer['parent_pid'] != 30756 or outer['maximum_starts'] != 1 or
            manager['state'] != 'UNKNOWN_RETAINED_NO_RETRY' or inner['state'] != 'UNKNOWN_RETAINED'):
        raise ValueError('Retained record scope differs from V577')
    manager_process = manager['extra']['manager']['process']
    observer_birth = manager['extra']['observer_birth']
    snapshot = {
        'schema': 'g2-v582-v577-retained-observation/1',
        'observed_utc': datetime.now(timezone.utc).isoformat(),
        'state': 'UNKNOWN_RETAINED_NO_RETRY',
        'user_console_last_line': 'V577_UNKNOWN_RETAINED_NO_RETRY',
        'actual_records': records,
        'manager_issue': manager['reason'],
        'manager_exception': manager['extra']['issue'],
        'observer_issue': inner['reason'],
        'issuer_creation_intent_recorded': True,
        'issuer_creation_API_issued_or_returned': 'UNKNOWN_0_TO_1',
        'issuer_resume_issued': inner['resume_issued'],
        'candidate_attempt_consumed': 1,
        'candidate_attempt_remaining': 0,
        'live_process_queries': {
            'console': query_process(30756, '134406621264898708'),
            'manager': query_process(manager_process['pid'], str(manager_process['created'])),
            'observer': query_process(observer_birth['pid'], str(observer_birth['created'])),
        },
        'protected_terminal_witness_present': WITNESS.is_file(),
        'host_stream_archives_present': {lane: (PACKAGE / f'host.{lane}.raw').is_file()
                                         for lane in ('stdout', 'stderr')},
        'formal_native_starts': manager['formal_native_starts'],
        'formal_native_remaining': 1,
        'automatic_retries': manager['automatic_retries'],
        'diagnostic_process_starts_of_candidate_roles': 0,
        'history_note': 'Actual outer journal name is host.outer.intent.json; prior audit checked publisher.outer.intent.json.',
    }
    snapshot['cold_codec_control'] = codec_control()
    with (HERE / 'retained.observation.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(snapshot, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps(snapshot, ensure_ascii=True))


if __name__ == '__main__':
    main()
