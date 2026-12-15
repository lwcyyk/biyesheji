"""Audit R47's pre-QPC read floor against existing files and archived meters."""
import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V544 = BASE / 'G2_V544_R47_RUNTIME_FLOOR_ADMISSION_CANDIDATE_V1'
CHUNK = 65536
CAP = 32 * 1024 * 1024


def check(condition, label):
    if not condition:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def pinned(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as source:
        raw = source.read(reference['bytes'] + 1)
    check(ref(path, raw) == reference, f'Changed input: {path.name}')
    return raw


def existing(path, size, digest):
    return pinned({'path': str(path), 'bytes': size, 'sha256': digest})


def interval(files, system_images):
    """Necessary listed-file costs with the existing algorithm and catalogue order."""
    requested = returned = admission_return_peak = body_calls = 0
    minimum_calls = stable_path_calls = metadata_calls_stable = 0
    tail_byte_overhead = 0
    for row in files:
        path = Path(row['path'])
        size = row['bytes']
        system = path in system_images
        metadata_bytes = 48 if system else 0
        calls = (size + CHUNK - 1) // CHUNK + 1
        extra = int(size % CHUNK != 0)
        body_calls += calls
        tail_byte_overhead += extra
        requested += size + 1 + extra + 2 * metadata_bytes
        # ExplicitIO charges returned-so-far + request before each call.
        # EOF consumes one admitted byte even though it returns zero.
        admission_return_peak = max(admission_return_peak, returned + metadata_bytes + size + 1)
        returned += size + 2 * metadata_bytes
        admission_return_peak = max(admission_return_peak, returned)
        path_visits = 1 + len(path.parents)
        # In addition to reading: two file checks, four stat/open/close sites,
        # plus four same-handle system calls where the pinned catalogue requires them.
        fixed = 6 + (4 if system else 0)
        minimum_calls += path_visits + fixed + calls
        stable_path_calls += 3 * path_visits + fixed + calls
        metadata_calls_stable += 3 * path_visits + fixed - 2  # open and close are not metadata
    return {'requested_bytes_minimum': requested, 'returned_bytes_on_success': returned,
            'returned_ceiling_minimum_for_admission': admission_return_peak,
            'minimum_explicit_call_attempts': minimum_calls,
            'stable_all_components_present_call_minimum': stable_path_calls,
            'stable_all_components_present_metadata_attempts': metadata_calls_stable,
            'body_read_calls_minimum': body_calls, 'nonaligned_eof_request_increment': tail_byte_overhead}


def old_validator(raw, path):
    tree = ast.parse(raw)
    wanted = {'AdmissionError', 'require', 'ExplicitIO', 'checked_path', 'PolicyValidator'}
    guarded = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in wanted]
    check({node.name for node in guarded} == wanted, 'V544_AUDIT_EXTRACTION')
    scope = {'Path': Path, 'hashlib': SimpleNamespace(sha256=sha256), 'SYSTEM_RUNTIME_IMAGES': {}}
    exec(compile(ast.Module(body=guarded, type_ignores=[]), str(path), 'exec'), scope)
    return scope['PolicyValidator']


def exercise(validator_type, sample, width, digest):
    existing(sample, width, digest)
    rows = [{'path': str(sample), 'bytes': width}]
    cost = interval(rows, {})
    baseline = validator_type()
    baseline.read_hashed(sample, digest, 'runtime', width)
    actual = baseline.io.totals['PRE_QPC_COST']
    check(actual['read_requested'] == cost['requested_bytes_minimum']
          and actual['read_returned'] == cost['returned_bytes_on_success']
          and actual['attempts'] == cost['stable_all_components_present_call_minimum'], 'ACTUAL_FIXTURE_COST')
    comparison = validator_type()
    comparison.io.limits = {'io_attempts': 1000, 'read_requested_bytes': width + 1,
                            'read_returned_bytes': width + 1}
    comparison.require_runtime_read_floor(rows)
    refusal = None
    try:
        comparison.read_hashed(sample, digest, 'runtime', width)
    except RuntimeError as error:
        refusal = str(error)
    check(refusal == ('PRE_QPC_READ_LIMIT' if width % CHUNK else None), 'LEGACY_FLOOR_COUNTEREXAMPLE')
    tight = validator_type()
    tight.io.limits = {'io_attempts': 1000, 'read_requested_bytes': width + 2, 'read_returned_bytes': width}
    tight.require_runtime_read_floor(rows)
    try:
        tight.read_hashed(sample, digest, 'runtime', width)
    except RuntimeError as error:
        check(str(error) == 'PRE_QPC_READ_LIMIT', 'RETURN_CEILING_COUNTEREXAMPLE')
    else:
        raise ValueError('Old returned ceiling unexpectedly completed')
    recent = comparison.source_reads[-1]
    check(recent['close_status'] == 'RETURNED_SUCCESS', 'PROBE_FILE_HANDLE_CLOSE')
    return {'source': {'path': str(sample), 'bytes': width, 'sha256': digest}, 'predicted': cost,
            'actual': {key: actual[key] for key in ('attempts', 'read_requested', 'read_returned')},
            'legacy_gate_at_body_plus_one': 'PASS', 'actual_loop_at_body_plus_one': refusal or 'PASS',
            'legacy_return_ceiling_at_body_only': 'PASS_BUT_READ_REFUSED', 'probed_handle_closed': True}


def main():
    gate_path = V544 / 'run_dsat_poison28_supervisor_r544.py'
    raw = existing(gate_path, 86858, '46f759e6072289770cc344e1a6e37541b8e2bacb5a57521fa1f3489069206c39')
    reconciled_path = BASE / 'G2_V543_REGRESSION_SOURCE_FLOOR_RECONCILIATION_V1/result.json'
    reconciled_raw = existing(reconciled_path, 7440, '3585342fb4666306e7595dd7f65bd8edaffdf628bc4ff26b0096f227675af288')
    r47 = json.loads(reconciled_raw)['R47']
    outer = json.loads(pinned(r47['same_window_observer']))
    published = json.loads(pinned(r47['original_readback']))
    systems = outer['images']
    published_files = [row for row in published['objects'] if not row['directory']]
    system_paths = {Path(row['path']) for row in systems}
    files = published_files + systems
    check(len(files) == len({row['identity'] for row in files}) == 152 and len(system_paths) == 22,
          'HISTORICAL_PHYSICAL_SCOPE')
    monitor = outer['candidate_gate']['meter']
    system_estimate = interval(systems, system_paths)
    check(system_estimate['requested_bytes_minimum'] == monitor['read_requested']
          and system_estimate['returned_bytes_on_success'] == monitor['read_returned']
          and system_estimate['stable_all_components_present_call_minimum'] == monitor['attempts']
          and system_estimate['stable_all_components_present_metadata_attempts'] == monitor['metadata_attempts'],
          'V486_SYSTEM_OBSERVATION_RECONCILIATION')
    full = interval(files, system_paths)
    check(sum(row['bytes'] for row in files) == 47536749, 'V543_FULL_BODY_BYTES')
    old_floor = r47['held_once_full_catalogue']['one_full_read_plus_EOF_per_object'] + 96 * len(system_paths)
    check(full['requested_bytes_minimum'] == old_floor + full['nonaligned_eof_request_increment'], 'FULL_EOF_DELTA')
    reversed_order = interval(list(reversed(files)), system_paths)
    check(reversed_order['requested_bytes_minimum'] == full['requested_bytes_minimum'], 'CATALOGUE_ORDER_INVARIANT')

    validator = old_validator(raw, gate_path)
    fixtures = [
        ('stderr.raw', 0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
        ('stdout.raw', 201, '41c4a3dff809f055fb918c08aa0ded491f723f28ef76d3727a6db697ee4f4b6f'),
        ('source.bin', 1048576, 'fbbab289f7f94b25736c58be46a994c441fd02552cc6022352e3d86d2fab7c83'),
    ]
    controls = [exercise(validator, V544 / 'HANDLE_CONTROL' / name, size, digest) for name, size, digest in fixtures]
    result = {'schema': 'g2-v585-r47-pre-qpc-floor-audit/1', 'state': 'V544_FLOOR_COUNTEREXAMPLE_AND_V486_RECONCILIATION',
              'V544_unchanged_source': ref(gate_path, raw), 'V543': ref(reconciled_path, reconciled_raw),
              'archive_refs': {'published': r47['original_readback'], 'guard_and_meter': r47['same_window_observer']},
              'stable_fixture_controls': controls,
              'V486_22_system_image_actual': {key: monitor[key] for key in ('attempts', 'read_requested', 'read_returned', 'metadata_attempts')},
              'V486_22_system_image_calculated': system_estimate,
              'V543_152_catalogue_static_price': {**full, 'file_count': len(files), 'legacy_requested_floor': old_floor,
                  'requested_deficit_against_32_MiB': full['requested_bytes_minimum'] - CAP,
                  'order_scope': 'historical publication rows followed by systems; not a frozen formal runtime policy',
                  'reversed_order_returned_ceiling_minimum': reversed_order['returned_ceiling_minimum_for_admission']},
              'scope': 'named R47 pre-QPC runtime loop only, excludes other owners, later policy reads and full failure costs',
              'actual_formal_excess': 'UNKNOWN', 'read_credit': 0, 'candidate_source_changes': 0,
              'formal_28_54_runs': 0, 'formal_native_starts': 0}
    with (HERE / 'read_floor.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': result['state'], 'V486_22_images': result['V486_22_system_image_actual'],
                      'archived_catalogue': result['V543_152_catalogue_static_price'], 'fixtures': len(controls)}))


if __name__ == '__main__':
    main()
