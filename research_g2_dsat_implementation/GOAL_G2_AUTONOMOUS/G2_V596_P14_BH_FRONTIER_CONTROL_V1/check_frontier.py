"""Check conditional B–H frontier and cap-refusal copies with the frozen P methods."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import types


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V595 = BASE / 'G2_V595_P14_LATE_FAILURE_BH_CONTROL_V1'
LEGACY_SHA = 'ffb2a88da1c672ec3a618e00311d1f7236263cb3f9b9771d657f89e7257c9ff4'
P = BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1/CANDIDATE/g2_native_job_zip_control_v14.py'
P_SHA = '7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63'
BASE_WITHOUT_OUTER_STDERR = 919612
BH_LIMIT = 1441792
P_ROOM = 112580
OUTER_STDERR = 409600


def need(condition, label):
    if not condition:
        raise ValueError(label)


def locked(path, size, digest):
    with path.open('rb', buffering=0) as handle:
        raw = handle.read(size + 1)
    need(len(raw) == size and sha256(raw).hexdigest() == digest, f'CHANGED_INPUT:{path.name}')
    return raw


def completed_frontier_sample(width):
    """Read controls already completed before the reader fixture's setup failure."""
    prefix = HERE / f'fixture_{width}'
    out = Path(f'{prefix}.stdout.raw')
    err = Path(f'{prefix}.stderr.raw')
    if not out.exists() and not err.exists():
        return None
    raw_out, raw_err = out.read_bytes(), err.read_bytes()
    account = json.loads(raw_out)
    artifacts = account['artifacts']
    need(b'synthetic receipt sync failure' in raw_err and b'AVAILABLE_ROLE_CHANNEL_PREFIX' in raw_err and
         account['receipt_sync_failure'] and account['receipt_close_attempted'] and
         artifacts['stdout.raw']['bytes'] == width and all(row['closed'] for row in artifacts.values()),
         'REUSED_FRONTIER_CONTROL_EVIDENCE')
    return {'raw_captured_input_bytes': width, 'actual_CP312_exception_stderr_bytes': len(raw_err),
            'known_mock_confirmed_P_artifact_bytes': sum(row['bytes'] for row in artifacts.values()
                                                        if row['protocol'] == 'CONFIRMED'),
            'stdout': {'path': str(out), 'bytes': len(raw_out), 'sha256': sha256(raw_out).hexdigest()},
            'stderr': {'path': str(err), 'bytes': len(raw_err), 'sha256': sha256(raw_err).hexdigest()},
            'reused_from_completed_initial_frontier_controls': True}


def legacy_controls():
    path = V595 / 'check_late_failure.py'
    module = types.ModuleType('_archived_P14_late_failure_fixture')
    module.__file__ = str(path)
    exec(compile(locked(path, 9934, LEGACY_SHA), str(path), 'exec'), module.__dict__)
    module.HERE = HERE
    source = locked(P, 100314, P_SHA)
    functions, order = module.extract(source)
    cases = []
    for name, below, above in (('fixed_P_artifact_room', 37186, 37187),
                                ('fixed_outer_stderr_slot', 102127, 102128),
                                ('illustrative_reallocation_with_exact_stderr', 74295, 74296)):
        shapes = []
        for value in (below, above):
            row = completed_frontier_sample(value) or module.run_control(functions, order, value)
            p_artifacts = row['known_mock_confirmed_P_artifact_bytes']
            stderr = row['actual_CP312_exception_stderr_bytes']
            bill = {'fixed_P_artifact_room': p_artifacts - P_ROOM,
                    'fixed_outer_stderr_slot': stderr - OUTER_STDERR,
                    'illustrative_reallocation_with_exact_stderr': BASE_WITHOUT_OUTER_STDERR + p_artifacts + stderr - BH_LIMIT}
            row.update(measured_delta_at_selected_frontier=bill[name],
                       exact_stderr_named_usage_once=BASE_WITHOUT_OUTER_STDERR + p_artifacts + stderr)
            shapes.append(row)
        need(shapes[0]['measured_delta_at_selected_frontier'] <= 0 < shapes[1]['measured_delta_at_selected_frontier'],
             f'EXPECTED_ADJACENT_FIXTURE_TRANSITION:{name}')
        cases.append({'branch': name, 'checks': shapes})
    return cases, source, module.PYTHON


READER_FIXTURE = r'''
import json
import queue
import threading
import traceback
from types import SimpleNamespace

INPUT = {}
WRITE = None
ROLE_BUS = None

# Model the small direct-ABI buffers required by the frozen read method.
# The source-only interpreter deliberately has no importable ctypes.
ctypes = SimpleNamespace(create_string_buffer=lambda n: SimpleNamespace(raw=bytes(n)),
                         c_uint32=lambda: SimpleNamespace(value=0), byref=lambda value: value)

def runtime():
    pass

block = b'Q' * 4096
pending = ([len(block).to_bytes(4, 'little'), block] if FRAMED else [block])
charged_bytes = []

def native_call(name, handle, data, count, count_pointer, _overlapped, **options):
    assert name == 'ReadFile' and handle == 9
    value = pending.pop(0)
    assert len(value) == count
    data.raw = value
    count_pointer.value = len(value)
    options['observe'](1, 0)
    return 1, 0

def entered_main(_):
    global ROLE_BUS
    artifacts = {'stdout.raw': 4, 'stderr.raw': 1}
    budget = {'artifact_caps': artifacts, 'frame_bytes': 65536}
    native = FixtureNative()
    native.io_results, native.pending, native.reader_threads = [], {}, []
    native.call = native_call
    native.meter = SimpleNamespace(take=lambda name, amount=1: charged_bytes.append((name, amount)))
    bus = FixtureBus()
    bus.raw_out, bus.raw_err = bytearray(), bytearray() if FRAMED else bytearray(b'X')
    bus.readers, bus.emergency, bus.native = [], [], native
    bus.lock, bus.queue = threading.RLock(), queue.Queue()
    bus.policy = {'resources':[{}, {}, {}, {}, {}, {}, {'approved_limit': budget}]}
    ROLE_BUS = bus
    name = 'H_s' if FRAMED else 'H_s.err'
    bus.reader(name, 9, framed=FRAMED)
    bus.readers[0][0].join(1)
    assert not bus.readers[0][0].is_alive() and not pending
    assert len(bus.emergency) == 2 and len(bus.raw_out) + len(bus.raw_err) == (4 if FRAMED else 1)
    assert bus.emergency[0]['full_refused_chunk_hex'] == block.hex()
    assert bus.emergency[1]['last_raw_hex'] == ('' if FRAMED else block.hex())
    assert native.io_results[-1]['payload_hex'] == block.hex()
    print(json.dumps({'retained_raw_before_refusal':len(bus.raw_out)+len(bus.raw_err),
        'returned_refused_chunk_bytes':len(block),'full_refused_hex_chars':len(bus.emergency[0]['full_refused_chunk_hex']),
        'last_raw_hex_chars':len(bus.emergency[1]['last_raw_hex']), 'native_payload_hex_chars':len(native.io_results[-1]['payload_hex']),
        'named_read_requests':sum(amount for name,amount in charged_bytes if name == 'read_bytes')},
        sort_keys=True),flush=True)
    raise Refusal('fixture terminal reporting after reader refusal')

main([])
'''


def reader_control(source, python, framed):
    text = source.decode('utf-8')
    tree = ast.parse(text)
    functions = {'need', 'canonical', 'diagnostic', 'main'}
    selected = [ast.get_source_segment(text, node) for node in tree.body
                if (isinstance(node, ast.FunctionDef) and node.name in functions) or
                   (isinstance(node, ast.ClassDef) and node.name == 'Refusal')]
    need(len(selected) == 5, 'FIXTURE_TOP_LEVEL_EXTRACTION')
    for cls, derived, methods in (('Native', 'FixtureNative', {'bytes_read'}),
                                  ('Bus', 'FixtureBus', {'capture_raw', 'reader'})):
        original = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == cls)
        members = [node for node in original.body if isinstance(node, ast.FunctionDef) and node.name in methods]
        need({node.name for node in members} == methods, 'FIXTURE_METHOD_EXTRACTION')
        selected.append(f'class {derived}:\n' + '\n\n'.join(
            '    ' + ast.get_source_segment(text, node) for node in members))
    fixture_source = '\n\n'.join(selected) + f'\n\nFRAMED = {framed!r}\n' + READER_FIXTURE
    compile(fixture_source, '<P14-reader-cap-control>', 'exec')
    loader = 'import sys;b=sys.stdin.buffer.read();exec(compile(b,"<P14-reader-cap-control>","exec"))'
    done = subprocess.run([str(python), '-I', '-S', '-B', '-u', '-X', 'utf8', '-c', loader],
                          input=fixture_source.encode('utf-8'), capture_output=True, timeout=15, check=False)
    mode = 'framed' if framed else 'nonframed'
    for lane, data in (('stdout', done.stdout), ('stderr', done.stderr)):
        with (HERE / f'reader_{mode}.v2.{lane}.raw').open('xb') as handle:
            handle.write(data)
    need(done.returncode == 1 and b'AVAILABLE_ROLE_CHANNEL_PREFIX' in done.stderr, 'FIXTURE_DEFAULT_EXCEPTION_GROUP')
    data = json.loads(done.stdout)
    copies = done.stderr.count(b'51' * 4096)
    need(copies == (2 if framed else 3), 'FIXTURE_EXACT_REFUSED_CHUNK_DUPLICATIONS')
    return {'mode': mode, 'model_read_and_cap_facts': data, 'actual_formatted_refused_chunk_hex_copies': copies,
            'actual_formatted_refused_chunk_ascii_bytes': copies * 8192, 'actual_CP312_stderr_bytes': len(done.stderr),
            'raw_stderr': {'path': str(HERE / f'reader_{mode}.v2.stderr.raw'), 'sha256': sha256(done.stderr).hexdigest()},
            'scope': 'frozen reader and native I/O logging methods with substituted ReadFile return and terminal trigger'}


def main():
    cases, source, python = legacy_controls()
    copies = [reader_control(source, python, framed) for framed in (False, True)]
    result = {'schema': 'g2-v596-P14-conditional-frontier-and-reader-copies/1',
              'state': 'P14_EXACT_ADJACENT_FIXTURE_FRONTIERS_AND_CAP_REFUSAL_COPIES',
              'late_receipt_frontiers': cases, 'cap_refusal_fixtures': copies,
              'successful_ordinary_CP312_fixture_starts': 8, 'retained_reader_fixture_setup_failure': 1,
              'formal_subject_starts': 0, 'formal_native_starts': 0,
              'if_all_shapes_required': 'proof must include observed duplicate refused-chunk fields and their reachable frame shapes',
              'protected_writes': 0, 'whole_B_H': 'OPEN', 'formal_R7_approved': None,
              'actual_formal_overrun': 'UNKNOWN',
              'scope': 'measured neighboring fixture values and exact default formatting with simulated writer/reader inputs; no reachability claim'}
    with (HERE / 'frontier_and_copies.actual.json').open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'state': result['state'], 'boundary_deltas': {
        c['branch']: [r['measured_delta_at_selected_frontier'] for r in c['checks']] for c in cases},
        'refused_hex_copies': [row['actual_formatted_refused_chunk_hex_copies'] for row in copies]}))


if __name__ == '__main__':
    main()
