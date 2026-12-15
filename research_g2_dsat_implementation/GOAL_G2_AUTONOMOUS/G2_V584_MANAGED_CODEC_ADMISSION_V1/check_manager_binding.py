"""Exercise the derived manager's real read-only source leases with a cold fixture."""
import ast
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import types


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PYTHON = Path(r'C:\Program Files\Python314\python.exe')
SDK_PATH = Path(r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py')
SD_OWNERS = ('S-1-5-18', 'S-1-5-32-544', 'S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464')
DIRECTORY = BASE / 'G2_NATIVE_FORMAL_ATTEMPT_584'


def check(condition, label):
    if not condition:
        raise ValueError(label)


def read_bound(path, size, digest):
    with Path(path).open('rb', buffering=0) as handle:
        body = handle.read(size + 1)
    check(len(body) == size and sha256(body).hexdigest() == digest, 'CHECK_SOURCE_BINDING')
    return body


def from_ref(ref):
    return read_bound(ref['path'], ref['bytes'], ref['sha256'])


def expect_rejection(callback, expected):
    try:
        callback()
    except ValueError as error:
        check(str(error) == expected, f'Unexpected refusal: {error}')
    else:
        raise ValueError(f'Unaccepted invalid case: {expected}')


def sdk_and_meter():
    sdk = types.ModuleType('_v584_manager_lease_check')
    sdk.__file__ = str(SDK_PATH)
    sys.modules[sdk.__name__] = sdk
    raw = read_bound(SDK_PATH, 187148, '1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
    exec(compile(raw, str(SDK_PATH), 'exec'), sdk.__dict__)
    limits = sdk.default_limits()
    limits['R2'].update(work_calls=10000, tail_calls=4096, work_read_bytes=64 * 1024 * 1024,
                        tail_read_bytes=8 * 1024 * 1024)
    return sdk, sdk.Win32(sdk.new_budget(limits))


def own_ordinary_identification(sdk, api, held):
    process = types.SimpleNamespace(value=api.GetCurrentProcess())
    token = api.token(process)
    check(token['type'] == 1 and not token['elevated'] and not token['appcontainer'], 'CHECK_ORDINARY_TOKEN')
    primary = wintypes.HANDLE()
    api.budget.charge('bound_control_primary_query')
    api.win(api.OpenProcessToken(process.value, 10, ctypes.byref(primary)), 'ordinary primary read handle')
    original = held.enter_context(sdk.OwnedHandle(api, primary.value, 'ordinary primary read handle'))
    ordinary = wintypes.HANDLE()
    api.budget.charge('bound_control_identification_copy')
    api.win(api.DuplicateTokenEx(original.value, 8, None, 1, 2, ctypes.byref(ordinary)), 'ordinary identification token')
    return held.enter_context(sdk.OwnedHandle(api, ordinary.value, 'ordinary identification token'))


def check_capsule(sdk, api, held, plan, driver, frame_node):
    read_ack, unused_write_ack = api.pipe(child_reads=True)
    held.enter_context(read_ack)
    held.enter_context(unused_write_ack)
    api.inherited(read_ack)
    capsule = {'directory': str(DIRECTORY), 'private_sddl': 'DEFINITIONS_ONLY',
               'source_records': plan['observer_source_records'], 'runtime_sources': plan['runtime_sources'],
               'contract_ref': {'scope': 'DEFINITIONS_ONLY'}, 'ack_read_handle': str(read_ack.value),
               'shared_deadline': {'--work-until': str(api.budget.work_until_ns),
                                   '--tail-until': str(api.budget.tail_until_ns)}}
    scope = {'capsule': capsule, 'driver': driver}
    exec(compile(ast.Module(body=[frame_node], type_ignores=[]), '<manager-frame-assignment>', 'exec'), scope)
    frame = scope['frame']
    digest = sha256(frame).hexdigest()
    closure = """
guarded = check_command_codec(CAPSULE['runtime_sources'], _code_open_events)
management_ack.close(tail=True)
assert not api.budget.live_handles and not api.budget.retained and not api.budget.process_starts
assert not _unknown_code_paths
print(json.dumps({'state':'PASS_BOUND_CAPSULE_DEFINITIONS_AND_CODEC','codec':guarded,
                  'driver_source_open_count':len(_code_open_events),'issuer_starts':api.budget.process_starts}))
"""
    loader = ('import sys,_sha2;'
              f'b=sys.stdin.buffer.read({len(frame) + 1});'
              f'assert len(b)=={len(frame)} and _sha2.sha256(b).hexdigest()=={digest!r};'
              'm={"__name__":"_v584_definitions_only"};'
              'exec(compile(b,"<v584-bound-capsule-control>","exec"),m);'
              f'exec(compile({closure!r},"<v584-check-codec-only>","exec"),m)')
    startup = subprocess.STARTUPINFO()
    startup.lpAttributeList = {'handle_list': [read_ack.value]}
    result = subprocess.run([str(PYTHON), '-I', '-S', '-B', '-u', '-X', 'utf8', '-c', loader], input=frame,
                            capture_output=True, timeout=25, startupinfo=startup, close_fds=True, check=False)
    if result.returncode or result.stderr:
        raise RuntimeError(f'Cold bound capsule returned {result.returncode}: {result.stderr[:1600]!r}')
    cold = json.loads(result.stdout)
    check(cold['state'] == 'PASS_BOUND_CAPSULE_DEFINITIONS_AND_CODEC', 'CHECK_CHILD_SCOPE')
    return {'frame_bytes': len(frame), 'frame_sha256': digest, 'ordinary_cold_fixture_starts': 1, **cold}


def main():
    package = json.loads((HERE / 'package.source.v1.json').read_bytes())
    plan = json.loads(from_ref(package['inputs']))
    manager = from_ref(package['manager'])
    driver = from_ref(package['driver'])
    check(not plan['dispatch_enabled'] and plan['candidate_attempt_remaining'] == 0, 'CHECK_PLAN_DISPATCH_CLOSED')
    sdk, api = sdk_and_meter()
    manager_tree = ast.parse(manager)
    wanted = {'require', 'pin_source', 'recheck', 'codec_authority', 'require_codec_descriptor',
              'pin_runtime_sources', 'recheck_runtime_sources', 'main'}
    functions = [node for node in manager_tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
    check({function.name for function in functions} == wanted, 'CHECK_MANAGER_FUNCTIONS')
    frame_nodes = [node for node in ast.walk(manager_tree) if isinstance(node, ast.Assign)
                   and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id == 'frame']
    check(len(frame_nodes) == 1, 'CHECK_MANAGER_FRAME_ASSIGNMENT')
    scope = {'api': api, 'os': os, 'Path': Path, 'PYTHON': PYTHON, 'DIRECTORY': DIRECTORY,
             'sha256': sha256, 'SD_OWNERS': SD_OWNERS, 'plan': plan}
    exec(compile(ast.Module(body=functions, type_ignores=[]), package['manager']['path'], 'exec'), scope)
    expect_rejection(scope['main'], 'MANAGEMENT_SUCCESSOR_ADMISSION')
    missing = {**plan, 'command_codec_objects': plan['command_codec_objects'][:1]}
    expect_rejection(lambda: scope['codec_authority'](missing), 'MANAGEMENT_CODEC_AUTHORITY_SET')
    changed = {**plan, 'command_codec_objects': [{**plan['command_codec_objects'][0], 'identity': '0' * 48},
                                                plan['command_codec_objects'][1]]}
    expect_rejection(lambda: scope['codec_authority'](changed), 'MANAGEMENT_CODEC_RUNTIME_JOIN')
    with ExitStack() as held:
        ordinary = own_ordinary_identification(sdk, api, held)
        start = api.budget.snapshot()
        sources, parents, codec_rows = scope['pin_runtime_sources'](held, ordinary, plan)
        scope['recheck_runtime_sources'](sources, parents, codec_rows, ordinary)
        cold = check_capsule(sdk, api, held, plan, driver, frame_nodes[0])
        scope['recheck_runtime_sources'](sources, parents, codec_rows, ordinary)
        end = api.budget.snapshot()
        altered_descriptor = {**codec_rows[0][1], 'descriptor_sha256': '0' * 64}
        expect_rejection(lambda: scope['require_codec_descriptor'](codec_rows[0][0], altered_descriptor, ordinary),
                         'MANAGEMENT_CODEC_ACTUAL_AUTHORITY')
        check(all(not handle.closed for handle, _ in sources), 'CHECK_SOURCE_HANDLES_HELD')

    closed = api.budget.snapshot()
    check(not api.budget.retained and closed['live_handles'] == 0 and closed['process_starts'] == 0,
          'CHECK_MANAGER_FIXTURE_CLOSURE')
    check(not DIRECTORY.exists(), 'CHECK_REAL_ATTEMPT_DIRECTORY_ABSENT')
    proof = {'schema': 'g2-v584-manager-source-custody-control/1', 'state': 'PASS_MANAGER_BOUND_READONLY_COLD_CAPSULE',
             'manager': package['manager'], 'source_count': len(sources), 'parent_count': len(parents),
             'source_body_bytes': sum(row['bytes'] for _, row in sources), 'command_codec_count': len(codec_rows),
             'source_window_work_calls_excluding_handle_closure': end['calls'] - start['calls'],
             'source_window_work_read_bytes': end['read_requests'] - start['read_requests'],
             'readonly_meter_after_close': closed, 'cold': cold,
             'negative_controls': ['disabled dispatch', 'missing codec object', 'mismatched source File ID',
                                   'mismatched descriptor on the same actual handle'],
             'private_observer_starts': 0, 'issuer_starts': 0, 'Entry_creates': 0, 'formal_native_starts': 0,
             'scope': 'ordinary fixture with existing source holds; no manager launch, protected process, or complete R1-R8 claim'}
    with (HERE / 'manager_binding.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(proof, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({key: proof[key] for key in ('state', 'source_count', 'parent_count',
                                                 'source_window_work_calls_excluding_handle_closure',
                                                 'source_window_work_read_bytes', 'readonly_meter_after_close')}))


if __name__ == '__main__':
    main()
