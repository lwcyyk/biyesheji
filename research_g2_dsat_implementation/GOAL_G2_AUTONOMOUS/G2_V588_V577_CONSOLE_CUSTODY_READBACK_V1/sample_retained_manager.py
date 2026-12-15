"""Read the retained V577 manager's kernel counters without opening process memory."""
import ctypes as ct
from ctypes import wintypes as wt
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
RECORD = BASE / 'G2_NATIVE_FORMAL_ATTEMPT_577' / 'management.unknown.json'
EXPECTED_RECORD_SHA = '18dcd5227269d4d34d9678a153622461f8ae9d59e52b27c5076540c8aad36cae'


class MemoryCountersEx(ct.Structure):
    _fields_ = [('cb', wt.DWORD), ('PageFaultCount', wt.DWORD)] + [
        (name, ct.c_size_t) for name in (
            'PeakWorkingSetSize', 'WorkingSetSize', 'QuotaPeakPagedPoolUsage', 'QuotaPagedPoolUsage',
            'QuotaPeakNonPagedPoolUsage', 'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage', 'PrivateUsage')]


def ticks(filetime):
    return (filetime.dwHighDateTime << 32) | filetime.dwLowDateTime


def main():
    with RECORD.open('rb', buffering=0) as stream:
        raw = stream.read(8193)
    if len(raw) > 8192 or sha256(raw).hexdigest() != EXPECTED_RECORD_SHA:
        raise ValueError('V577 retained management record differs')
    fingerprint = json.loads(raw)['extra']['manager']['process']
    kernel = ct.WinDLL('kernel32', use_last_error=True)
    api_counts = {}

    def binding(name, args, returns):
        method = getattr(kernel, name)
        method.argtypes = args
        method.restype = returns

        def counted(*values):
            api_counts[name] = api_counts.get(name, 0) + 1
            return method(*values)

        return counted

    open_process = binding('OpenProcess', [wt.DWORD, wt.BOOL, wt.DWORD], wt.HANDLE)
    close = binding('CloseHandle', [wt.HANDLE], wt.BOOL)
    get_pid = binding('GetProcessId', [wt.HANDLE], wt.DWORD)
    get_times = binding('GetProcessTimes', [wt.HANDLE] + [ct.POINTER(wt.FILETIME)] * 4, wt.BOOL)
    get_image = binding('QueryFullProcessImageNameW', [wt.HANDLE, wt.DWORD, wt.LPWSTR, ct.POINTER(wt.DWORD)], wt.BOOL)
    wait = binding('WaitForSingleObject', [wt.HANDLE, wt.DWORD], wt.DWORD)
    wall = binding('GetSystemTimePreciseAsFileTime', [ct.POINTER(wt.FILETIME)], None)
    memory = binding('K32GetProcessMemoryInfo', [wt.HANDLE, ct.POINTER(MemoryCountersEx), wt.DWORD], wt.BOOL)

    def profile(handle):
        fields = [wt.FILETIME() for _ in range(4)]
        if not get_times(handle, *(ct.byref(field) for field in fields)):
            raise ct.WinError(ct.get_last_error())
        width = wt.DWORD(512)
        image = ct.create_unicode_buffer(width.value)
        if not get_image(handle, 0, image, ct.byref(width)):
            raise ct.WinError(ct.get_last_error())
        state = wait(handle, 0)
        if state not in (0, 258):
            raise ct.WinError(ct.get_last_error())
        return {'pid': get_pid(handle), 'created': str(ticks(fields[0])), 'exited': str(ticks(fields[1])),
                'image': image.value, 'wait': state}

    result = {'schema': 'g2-v588-v577-retained-manager-counter-sample/1',
              'observed_utc': datetime.now(timezone.utc).isoformat(), 'state': 'UNKNOWN',
              'observation_scope': 'query-only re-open joined to original recorded PID and creation FILETIME',
              'input': {'path': str(RECORD), 'bytes': len(raw), 'sha256': EXPECTED_RECORD_SHA},
              'process_access': 'PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE',
              'formal_native_starts': 0, 'new_subject_starts': 0}
    handle = open_process(0x101000, False, fingerprint['pid'])
    if not handle:
        result['open_winerror'] = ct.get_last_error()
    else:
        try:
            begin = profile(handle)
            if (begin['pid'] != fingerprint['pid'] or begin['created'] != str(fingerprint['created']) or
                    begin['image'].casefold() != fingerprint['image'].casefold()):
                raise ValueError('Query handle refers to a different process instance')
            result['before'] = begin
            fields = MemoryCountersEx()
            fields.cb = ct.sizeof(fields)
            if memory(handle, ct.byref(fields), fields.cb):
                result['measured'] = {key: getattr(fields, key) for key in (
                    'WorkingSetSize', 'PeakWorkingSetSize', 'PagefileUsage', 'PeakPagefileUsage', 'PrivateUsage')}
            else:
                result['memory_winerror'] = ct.get_last_error()
            sample_time = wt.FILETIME()
            wall(ct.byref(sample_time))
            after = profile(handle)
            result.update(after=after, memory_counter_buffer_bytes=fields.cb)
            if begin == after and after['wait'] == 258 and after['exited'] == '0':
                elapsed = ticks(sample_time) - int(after['created'])
                if elapsed >= 0:
                    result['wall_elapsed_from_manager_creation_seconds'] = elapsed // 10_000_000
                result['state'] = 'ORIGINAL_INSTANCE_LIVE_AFTER_COUNTER_SAMPLE'
            else:
                result['state'] = 'LIFETIME_CHANGED_DURING_SAMPLE'
        except (OSError, ValueError) as error:
            result['issue'] = {'type': type(error).__name__, 'winerror': getattr(error, 'winerror', None),
                               'message': str(error)[:160]}
        finally:
            result['query_handle_close_returned'] = bool(close(handle))
    result['direct_named_api_calls'] = api_counts
    result['scope_limits'] = ['manager only; no access to process memory contents',
                              'observed kernel peaks through this sample, no hard resource bound or formal process-tree result',
                              'wall age from OS creation FILETIME is not an R8 monotonic duration receipt',
                              'read-only re-open does not establish the console-owned handle or pipe EOF']
    with (HERE / 'manager_counter_sample.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps(result, ensure_ascii=True))


if __name__ == '__main__':
    main()
