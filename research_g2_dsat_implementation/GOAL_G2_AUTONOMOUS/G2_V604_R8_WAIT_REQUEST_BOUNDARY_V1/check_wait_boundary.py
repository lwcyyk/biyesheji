"""Compare wait requests against the Windows clock using an ordinary local event."""

import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
import sys
import time


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WAIT_TIMEOUT = 258
BUILD_SHA = 'efd32f5aee20c4d07d4e5b12e553ad37e0b7ea6456d5795e8e3acc0245aed121'
V603_SHA = '19b6f848f7f438f745237505dd7bf06e8c9fc18a4c781be4eee702c03e49cf9f'


def check(condition, label):
    if not condition:
        raise RuntimeError(label)


def reference(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def read_locked(row):
    path = Path(row['path'])
    check(path.is_relative_to(BASE), 'SOURCE_SCOPE')
    raw = path.read_bytes()
    check(reference(path, raw) == row, f'SOURCE_CHANGED:{path.name}')
    return raw.decode('utf-8')


def identify_sites():
    build = BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1' / 'build_chain.actual.json'
    prior = BASE / 'G2_V603_CURRENT_R8_DEADLINE_JOIN_V1' / 'R8_epoch_join.actual.json'
    build_ref = reference(build, build.read_bytes())
    prior_ref = reference(prior, prior.read_bytes())
    check(build_ref['sha256'] == BUILD_SHA and prior_ref['sha256'] == V603_SHA, 'PINS_CHANGED')
    build_result = json.loads(read_locked(build_ref))
    entry_wait = next(row['candidate'] for row in build_result['isolated_sources']
                      if Path(row['candidate']['path']).name == 'g2_native_entry_dispatch_v3.h')
    groups = [
        ('Entry work', entry_wait, '(DWORD)(left > 1000.0 ? 1000.0 : left)', 'residual_clamped'),
        ('ROOT work', build_result['builds']['ROOT']['source'], 'if(root_wait(1000))break', 'fixed_1000ms'),
        ('S collection', build_result['builds']['S']['source'], 'if(wait_terminal(1000))break', 'fixed_1000ms'),
        ('issuer work', build_result['builds']['issuer']['source'], 'WaitForSingleObject(entry_live.original.hProcess,1000)', 'fixed_1000ms'),
        ('issuer tail', build_result['builds']['issuer']['source'], 'WaitForSingleObject(entry_live.original.hProcess,100)', 'fixed_100ms'),
    ]
    sites = []
    for role, row, marker, request in groups:
        lines = [i for i, line in enumerate(read_locked(row).splitlines(), 1) if marker in line]
        check(len(lines) == 1, f'SOURCE_SITE_AMBIGUOUS:{role}')
        sites.append({'role_stage': role, 'source': row, 'line': lines[0], 'request': request})
    return build_ref, prior_ref, sites


def clamped_wait_ms(now_ticks, cutoff_ticks, frequency, maximum_ms):
    return min(maximum_ms, max(0, cutoff_ticks - now_ticks) * 1000 // frequency)


def winapi(kernel, name, arguments, result):
    function = getattr(kernel, name)
    function.argtypes = arguments
    function.restype = result
    return function


def sample_event():
    kernel = ct.WinDLL(r'C:\Windows\System32\kernel32.dll', use_last_error=True)
    query = winapi(kernel, 'QueryPerformanceCounter', [ct.POINTER(ct.c_int64)], wt.BOOL)
    query_freq = winapi(kernel, 'QueryPerformanceFrequency', [ct.POINTER(ct.c_int64)], wt.BOOL)
    create = winapi(kernel, 'CreateEventW', [ct.c_void_p, wt.BOOL, wt.BOOL, wt.LPCWSTR], wt.HANDLE)
    wait = winapi(kernel, 'WaitForSingleObject', [wt.HANDLE, wt.DWORD], wt.DWORD)
    signal = winapi(kernel, 'SetEvent', [wt.HANDLE], wt.BOOL)
    close = winapi(kernel, 'CloseHandle', [wt.HANDLE], wt.BOOL)
    sample = ct.c_int64()
    check(query_freq(ct.byref(sample)) and sample.value > 1000, 'QPC_FREQUENCY')
    frequency = sample.value

    def qpc():
        check(query(ct.byref(sample)), 'QPC_COUNTER')
        return sample.value

    before = qpc()
    python_now = time.perf_counter_ns()
    after = qpc()
    low = before * 1_000_000_000 // frequency
    high = (after * 1_000_000_000 + frequency - 1) // frequency
    check(low - 1 <= python_now <= high + 1, 'PYTHON_CLOCK_BRACKET')

    first_millisecond = (frequency + 999) // 1000
    boundaries = [(-1, 0), (0, 0), (1, 0), (first_millisecond - 1, 0), (first_millisecond, 1),
                  (frequency, 1000), (2 * frequency, 1000)]
    checked = []
    for remaining, expected in boundaries:
        actual = clamped_wait_ms(0, remaining, frequency, 1000)
        check(actual == expected, 'WAIT_REQUEST_BOUNDARY')
        checked.append({'remaining_ticks': remaining, 'request_ms': actual})

    event = create(None, True, False, None)
    check(event, f'CREATE_ORDINARY_EVENT:{ct.get_last_error()}')
    observed = []
    try:
        for label, window_ms, quantum_ms, clamp in (
            ('fixed_work', 100, 1000, False),
            ('clamped_work', 100, 1000, True),
            ('fixed_tail', 25, 100, False),
            ('clamped_tail', 25, 100, True),
        ):
            start = qpc()
            cutoff = start + window_ms * frequency // 1000
            request = clamped_wait_ms(start, cutoff, frequency, quantum_ms) if clamp else quantum_ms
            outcome = wait(event, request)
            end = qpc()
            check(outcome == WAIT_TIMEOUT, 'UNSIGNALED_EVENT_WAIT_RESULT')
            observed.append({'case': label, 'requested_ms': request, 'return': outcome,
                             'start_qpc': start, 'cutoff_qpc': cutoff, 'returned_qpc': end,
                             'actual_elapsed_ms': (end - start) * 1000 / frequency,
                             'returned_minus_cutoff_ms': (end - cutoff) * 1000 / frequency})
        check(signal(event), 'SIGNAL_ORDINARY_EVENT')
        check(wait(event, 0) == 0, 'ZERO_WAIT_SIGNAL_CONTROL')
    finally:
        check(close(event), 'CLOSE_ORDINARY_EVENT')

    return {'frequency': frequency, 'same_process_python_perf_counter_ns': python_now,
            'qpc_bracket': [before, after], 'runtime': sys.version.split()[0],
            'runtime_path': sys.executable, 'arithmetic_boundary_rows': checked,
            'wait_observations': observed, 'signaled_zero_wait': 0, 'event_close_returned': True}


def main():
    output = HERE / 'R8_wait_boundary.actual.json'
    check(not output.exists(), 'EXISTING_EVIDENCE')
    build, prior, sites = identify_sites()
    result = {'schema': 'g2-v604-r8-wait-request-boundary/1',
              'state': 'CURRENT_FIXED_WAIT_REQUESTS_CROSS_RESIDUAL_BUDGET_ORDINARY_CONTROL',
              'scope': reference(HERE / 'SCOPE.md', (HERE / 'SCOPE.md').read_bytes()),
              'build': build, 'V603_epoch_join': prior, 'source_sites': sites,
              'ordinary_Windows_event': sample_event(),
              'formal_actual_overrun': 'UNKNOWN', 'formal_R8_approved': None,
              'formal_native_starts': 0, 'new_role_starts': 0, 'protected_writes': 0}
    with output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
        stream.write('\n')
    print(json.dumps(result['ordinary_Windows_event']['wait_observations']))


if __name__ == '__main__':
    main()
