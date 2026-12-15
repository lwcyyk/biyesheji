"""Read the pinned Python runtime clocks without importing any production role."""

import ast
import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
P_HISTORY = BASE / 'G2_V595_P14_LATE_FAILURE_BH_CONTROL_V1' / 'late_failure_BH.actual.json'
BUILD = BASE / 'G2_V605_R8_BOUNDED_NATIVE_WAIT_V1' / 'build_chain.actual.json'
CHILD = '''\
import sys, time
print((sys.version.split()[0], sys.executable,
       time.get_clock_info('perf_counter').implementation,
       time.get_clock_info('monotonic').implementation,
       time.get_clock_info('monotonic').resolution), flush=True)
for sample in range(64):
    before = time.perf_counter_ns()
    value = time.monotonic_ns()
    after = time.perf_counter_ns()
    print((sample, before, value, after), flush=True)
    time.sleep(0.004)
'''


def check(ok, label):
    if not ok:
        raise RuntimeError(label)


def reference(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def pinned(path, digest):
    raw = path.read_bytes()
    result = reference(path, raw)
    check(result['sha256'] == digest, f'CANDIDATE_REFERENCE_CHANGED:{path.name}')
    return raw, result


def save(path, data):
    with path.open('xb') as stream:
        check(stream.write(data) == len(data), 'RECEIPT_SHORT_WRITE')


def identity(path):
    st = path.stat()
    return {'volume_serial': st.st_dev, 'file_index': st.st_ino, 'size': st.st_size,
            'mtime_ns': st.st_mtime_ns}


def winapi(kernel, name, parameters, result):
    function = getattr(kernel, name)
    function.argtypes, function.restype = parameters, result
    return function


def observe_clock(path):
    kernel = ct.WinDLL(r'C:\Windows\System32\kernel32.dll', use_last_error=True)
    counter = winapi(kernel, 'QueryPerformanceCounter', [ct.POINTER(ct.c_int64)], wt.BOOL)
    frequency = winapi(kernel, 'QueryPerformanceFrequency', [ct.POINTER(ct.c_int64)], wt.BOOL)
    times = winapi(kernel, 'GetProcessTimes', [wt.HANDLE] + [ct.POINTER(wt.FILETIME)] * 4, wt.BOOL)
    process_id = winapi(kernel, 'GetProcessId', [wt.HANDLE], wt.DWORD)

    def query(function):
        value = ct.c_int64()
        check(function(ct.byref(value)) and value.value > 0, function.__name__)
        return value.value

    before_id = identity(path)
    rate = query(frequency)
    parent_before = query(counter)
    with subprocess.Popen([str(path), '-I', '-S', '-B', '-u', '-X', 'utf8', '-c', CHILD],
                          cwd=HERE, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW) as process:
        try:
            stdout, stderr = process.communicate(timeout=8)
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate(timeout=3)
            save(HERE / 'clock.stdout.raw', stdout)
            save(HERE / 'clock.stderr.raw', stderr)
            raise
        parent_after = query(counter)
        pid = process_id(int(process._handle))
        created, exited, cpu_kernel, cpu_user = (wt.FILETIME() for _ in range(4))
        got_times = times(int(process._handle), *(ct.byref(item) for item in (created, exited, cpu_kernel, cpu_user)))
        observed = {'pid': pid, 'same_original_handle': bool(got_times and pid == process.pid),
                    'created_filetime': str(created.dwHighDateTime * (1 << 32) + created.dwLowDateTime),
                    'exited_filetime': str(exited.dwHighDateTime * (1 << 32) + exited.dwLowDateTime),
                    'exit_code': process.returncode, 'stdout_eof': True, 'stderr_eof': True}
    save(HERE / 'clock.stdout.raw', stdout)
    save(HERE / 'clock.stderr.raw', stderr)
    check(observed['exit_code'] == 0 and not stderr and observed['same_original_handle'] and
          0 < int(observed['created_filetime']) < int(observed['exited_filetime']), 'ORDINARY_CLOCK_CHILD_TERMINAL')
    check(identity(path) == before_id and before_id['file_index'] != 0, 'RUNTIME_IDENTITY_DRIFT')
    rows = [ast.literal_eval(line) for line in stdout.decode('ascii').splitlines()]
    version, loaded_path, clock_perf, clock_mono, resolution = rows[0]
    check(Path(loaded_path) == path and version.startswith('3.12.') and len(rows) == 65 and
          clock_perf == 'QueryPerformanceCounter()', 'PINNED_CLOCK_RUNTIME')
    floor_ns = parent_before * 1_000_000_000 // rate - 1
    ceil_ns = (parent_after * 1_000_000_000 + rate - 1) // rate + 1
    intervals = []
    old_qpc, old_mono = floor_ns, 0
    same_resolution_step_pairs = 0
    for expected, (ordinal, qpc_before, monotonic, qpc_after) in enumerate(rows[1:]):
        check(ordinal == expected and old_qpc <= qpc_before <= qpc_after <= ceil_ns and
              old_mono <= monotonic, 'CHILD_CLOCK_ORDER_OR_OS_QPC_BRACKET')
        if expected and monotonic == old_mono:
            same_resolution_step_pairs += 1
        intervals.append((monotonic - qpc_after, monotonic - qpc_before))
        old_qpc, old_mono = qpc_after, monotonic
    lo_sample = max(range(64), key=lambda i: intervals[i][0])
    hi_sample = min(range(64), key=lambda i: intervals[i][1])
    lo, hi = intervals[lo_sample][0], intervals[hi_sample][1]
    return {'parent': {'runtime': sys.version.split()[0], 'path': sys.executable,
                       'qpc_frequency_hz': rate, 'qpc_before_launch': parent_before,
                       'qpc_after_dual_eof_and_exit': parent_after},
            'child': {**observed, 'runtime': version, 'executable_identity_before_after': before_id,
                      'perf_counter': clock_perf, 'monotonic': clock_mono, 'monotonic_resolution_s': resolution},
            'samples': len(intervals), 'consecutive_equal_monotonic_pairs': same_resolution_step_pairs,
            'all_child_qpc_samples_within_parent_qpc_bracket': True,
            'constant_offset_model': {'largest_lower_ns': lo, 'smallest_upper_ns': hi,
                                      'largest_lower_sample': lo_sample, 'smallest_upper_sample': hi_sample,
                                      'intersection_empty': lo > hi, 'disjoint_gap_ns': max(0, lo - hi)},
            'stdout': reference(HERE / 'clock.stdout.raw', stdout),
            'stderr': reference(HERE / 'clock.stderr.raw', stderr)}


def main():
    check(all(not (HERE / name).exists() for name in ('clock.actual.json','clock.stdout.raw','clock.stderr.raw')),
          'EXISTING_CLOCK_EVIDENCE')
    history, history_ref = pinned(P_HISTORY, '9ac00105edaaafa5c0e1572071ceadb7a6c287d689a48cd03a3558306eabe899')
    manifest, build_ref = pinned(BUILD, 'f0f1e9cf63b9f80fefc72f5555fcf3da698f8941e2cffa7e46f9b20aac7a1d89')
    build = json.loads(manifest)
    expected = json.loads(history)['actual_interpreter']
    path = Path(expected['path'])
    runtime_raw, runtime_ref = pinned(path, expected['sha256'])
    check(runtime_ref == expected and not build['qualified_for_dispatch'], 'PINNED_ORDINARY_SCOPE')
    del runtime_raw
    actual = observe_clock(path)
    check(reference(path, path.read_bytes()) == expected, 'RUNTIME_BYTE_DRIFT')
    result = {'schema': 'g2-v606-cross-runtime-clock/1', 'state': 'ORDINARY_P_RUNTIME_CLOCK_MEASURED',
              'build': build_ref, 'interpreter_history': history_ref, 'P_interpreter': runtime_ref,
              'scope': reference(HERE / 'SCOPE.md', (HERE / 'SCOPE.md').read_bytes()), 'measurement': actual,
              'formal_P_role_imports': 0, 'protected_writes': 0, 'formal_native_starts': 0,
              'formal_R8_approved': None, 'formal_common_epoch_qualified': False}
    json_raw = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    save(HERE / 'clock.actual.json', json_raw)
    print(json.dumps({'state': result['state'], 'clock': actual['child']['monotonic'],
                      'constant_offset_model': actual['constant_offset_model']}))


if __name__ == '__main__':
    main()
