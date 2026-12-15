"""Measure the frozen P late-failure rendering with synthetic streams and real CPython."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
P = BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1/CANDIDATE/g2_native_job_zip_control_v14.py'
PYTHON = Path(r'D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\python.exe')
BH = BASE / 'G2_V594_NATIVE_RAW_LANE_BH_LEDGER_V1/raw_lanes_and_BH.actual.json'


def need(condition, label):
    if not condition:
        raise ValueError(label)


def checked(path, size, digest):
    with path.open('rb', buffering=0) as source:
        raw = source.read(size + 1)
    need(len(raw) == size and sha256(raw).hexdigest() == digest, f'BOUND_SOURCE:{path.name}')
    return raw, {'path': str(path), 'bytes': size, 'sha256': digest}


def extract(body):
    text = body.decode('utf-8')
    tree = ast.parse(text)
    names = {'Refusal', 'need', 'canonical', 'Evidence', 'main'}
    selected = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    need({node.name for node in selected} == names, 'FROZEN_P_ABORT_ARTIFACT_SOURCE')
    controller = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'controller')
    order = []
    for node in controller.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if (isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) and
                    call.func.value.id == 'writer' and call.func.attr == 'write' and
                    isinstance(call.args[0], ast.Constant)):
                order.append(ast.literal_eval(call.args[0]))
    need(order[-6:] == ['stdout.raw', 'stderr.raw', 'PROCESS_AND_JOB_IDENTITIES.json', 'OWNERSHIP_LEDGER.json',
                        'EXIT_AND_CLEANUP.json', 'PROBE_RECEIPT.json'], 'FROZEN_ARTIFACT_WRITE_ORDER')
    return '\n\n'.join(ast.get_source_segment(text, node) for node in selected), order


FIXTURE = r'''
import json
from types import SimpleNamespace

INPUT = {}
WRITE = None
ROLE_BUS = None
account = {"payload_requested":0,"receipt_sync_failure":False,"receipt_close_attempted":False}

class MemoryStream:
    def __init__(self, name):
        self.name = name
        self.data = b""
        self.closed = False
    def write(self, body):
        assert not self.closed and not self.data
        self.data = body
        return len(body)
    def flush(self):
        assert not self.closed
    def fileno(self):
        return self.name
    def close(self):
        self.closed = True

def fsync(name):
    if name == 'PROBE_RECEIPT.json':
        account['receipt_sync_failure'] = True
        raise OSError('synthetic receipt sync failure')

def io(_operation, callback, *args):
    return callback(*args)

def take(counter, count):
    assert counter == 'payload' and count >= 0
    account['payload_requested'] += count

def runtime():
    pass

os = SimpleNamespace(fsync=fsync)

def entered_main(_):
    global WRITE, ROLE_BUS
    w = Evidence.__new__(Evidence)
    w.context = {'run_id':'a'*64,'source_digest':'b'*64,'policy_digest':'c'*64,'controller':{'pid':11}}
    w.policy = {'supervision':{'fixture':'LATE_RECEIPT_SYNC_FAILURE'}}
    w.meter = SimpleNamespace(take=take)
    w.caps = {name:1048576 for name in SEQUENCE}
    w.records = {'SOURCE_AND_PLATFORM_LOCK.json':{'protocol':'CONFIRMED'}}
    w.streams = {name:{'stream':MemoryStream(name),'close_attempted':False} for name in SEQUENCE}
    WRITE = w
    raw_out = b'Q'*WIDTH
    raw_err = b''
    io_records = [{'api':'ReadFile','requested':WIDTH,'returned':WIDTH,'payload_hex':raw_out.hex()}] if WIDTH else []
    ROLE_BUS = SimpleNamespace(raw_out=raw_out,raw_err=raw_err,emergency=[],
                               native=SimpleNamespace(pending={},io_results=io_records))
    artifacts = {'stdout.raw':raw_out,'stderr.raw':raw_err,
                 'PROCESS_AND_JOB_IDENTITIES.json':canonical({'observation':'FIXTURE'}),
                 'OWNERSHIP_LEDGER.json':canonical({'explicit_IO_P':io_records,'ownership':'FIXTURE'}),
                 'EXIT_AND_CLEANUP.json':canonical({'cleanup':'FIXTURE'}),
                 'PROBE_RECEIPT.json':canonical({'result':'FIXTURE'})}
    for name in SEQUENCE:
        w.write(name,artifacts[name])
    return 0

try:
    main([])
finally:
    account['receipt_close_attempted'] = WRITE.streams['PROBE_RECEIPT.json']['close_attempted']
    account['artifacts'] = {name:{'bytes':len(record['stream'].data),'closed':record['stream'].closed,
                                'protocol':WRITE.records[name]['protocol']}
                            for name,record in WRITE.streams.items()}
    print(json.dumps(account),flush=True)
'''


def run_control(operations, write_order, width):
    source = operations + '\n\n' + f'WIDTH = {width}\nSEQUENCE = {write_order[-6:]!r}\n' + FIXTURE
    loader = 'import sys;b=sys.stdin.buffer.read();exec(compile(b,"<P14-late-receipt-control>","exec"))'
    result = subprocess.run([str(PYTHON), '-I', '-S', '-B', '-u', '-X', 'utf8', '-c', loader],
                            input=source.encode('ascii'), capture_output=True, timeout=15, check=False)
    prefix = HERE / f'fixture_{width}'
    for lane, body in (('stdout', result.stdout), ('stderr', result.stderr)):
        with Path(f'{prefix}.{lane}.raw').open('xb') as out:
            out.write(body)
    need(result.returncode == 1 and b'synthetic receipt sync failure' in result.stderr and
         b'AVAILABLE_ROLE_CHANNEL_PREFIX' in result.stderr, f'UNEXPECTED_CPTHON_RENDERING:{width}')
    frame = json.loads(result.stdout)
    artifacts = frame['artifacts']
    need(frame['receipt_sync_failure'] and frame['receipt_close_attempted'] and
         all(row['closed'] and row['protocol'] == ('UNKNOWN' if name == 'PROBE_RECEIPT.json' else 'CONFIRMED')
             for name, row in artifacts.items()), f'NAMED_ARTIFACT_PREFIX:{width}')
    p_committed = sum(row['bytes'] for row in artifacts.values() if row['protocol'] == 'CONFIRMED')
    need(width == artifacts['stdout.raw']['bytes'] and frame['payload_requested'] == sum(row['bytes'] for row in artifacts.values()),
         f'FIXTURE_COEXISTENCE_ARITHMETIC:{width}')
    return {'raw_captured_input_bytes': width, 'actual_CP312_exception_stderr_bytes': len(result.stderr),
            'known_mock_confirmed_P_artifact_bytes': p_committed,
            'unknown_mock_receipt_requested_bytes': artifacts['PROBE_RECEIPT.json']['bytes'],
            'stdout': {'path': f'{prefix}.stdout.raw', 'bytes': len(result.stdout), 'sha256': sha256(result.stdout).hexdigest()},
            'stderr': {'path': f'{prefix}.stderr.raw', 'bytes': len(result.stderr), 'sha256': sha256(result.stderr).hexdigest()},
            'artifact_protocols': artifacts, 'process_exit': result.returncode}


def main():
    p, p_ref = checked(P, 100314, '7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63')
    _, py_ref = checked(PYTHON, 107312, '50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869')
    b, bh_ref = checked(BH, 9943, 'b2c9c71f09bd01ebdedadbfb81342fd9d7fdaf7a18f45d5cf3973888632bec83')
    bh = json.loads(b)
    operations, order = extract(p)
    cases = [run_control(operations, order, n) for n in (0, 32768, 65536, 131072)]
    retained_budget = bh['partial_B_H']['remaining_for_all_other_producers_in_illustrative_vector']
    outer_stderr_cap = bh['historical_cap_vector_conditional_keeper_seal']['caps'][-1]
    need((retained_budget, outer_stderr_cap) == (112580, 409600), 'V594_CONDITIONAL_VECTOR')
    for row in cases:
        row['P_artifacts_minus_remaining_named_reservation'] = row['known_mock_confirmed_P_artifact_bytes'] - retained_budget
        row['stderr_minus_already_reserved_outer_stderr_cap'] = row['actual_CP312_exception_stderr_bytes'] - outer_stderr_cap
        row['same_outer_stderr_not_charged_as_extra_retainer'] = True
    need(cases[2]['P_artifacts_minus_remaining_named_reservation'] > 0 and
         cases[2]['stderr_minus_already_reserved_outer_stderr_cap'] < 0 and
         cases[3]['stderr_minus_already_reserved_outer_stderr_cap'] > 0, 'TWO_DIMENSIONS_MUST_BE_SEPARATE')
    need(cases[2]['actual_CP312_exception_stderr_bytes'] - cases[0]['actual_CP312_exception_stderr_bytes'] >=
         4 * cases[2]['raw_captured_input_bytes'], 'MEASURED_TWO_HEX_COPIES')
    record = {'schema': 'g2-v595-P14-late-receipt-R7-same-file-account/1',
              'state': 'P14_LATE_FAILURE_RENDERING_AND_BH_CONDITION_MEASURED',
              'frozen_P': p_ref, 'actual_interpreter': py_ref, 'prior_BH': bh_ref, 'cases': cases,
              'format_scope': 'CPython process default unhandled group rendering measured; Writer I/O and prior role streams are memory substitutes',
              'conditional_comparison_not_actual_overrun': 'At the chosen V594 vector, charge the synthetic prefix of P artifacts against B–H room and charge rendered stderr to the same issuer-facing P stderr lane already reserved',
              'whole_B_H': 'OPEN', 'formal_R7_approved': None, 'actual_formal_overrun': 'UNKNOWN',
              'ordinary_formatter_fixture_starts': len(cases), 'verification_roles_started': 0,
              'formal_native_starts': 0, 'protected_writes': 0}
    with (HERE / 'late_failure_BH.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(record, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': record['state'], 'cases': [
        [row['raw_captured_input_bytes'], row['actual_CP312_exception_stderr_bytes'],
         row['known_mock_confirmed_P_artifact_bytes'], row['P_artifacts_minus_remaining_named_reservation'],
         row['stderr_minus_already_reserved_outer_stderr_cap']] for row in cases]}))


if __name__ == '__main__':
    main()
