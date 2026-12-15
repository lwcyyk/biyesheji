"""Link the frozen CC01 matrix and check exact A bytes through the real file Writer."""
import ast
from hashlib import sha256
import json
import os
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ARTIFACT = 'SOURCE_AND_PLATFORM_LOCK.json'


def check(ok, label):
    if not ok:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def locked(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as stream:
        raw = stream.read(reference['bytes'] + 1)
    check(all(ref(path, raw)[key] == reference[key] for key in ('bytes', 'sha256')), f'FROZEN_SOURCE:{path.name}')
    return raw


def pinned(path, width, digest):
    return {'path': str(path), 'bytes': width, 'sha256': digest}


def masked(raw, names):
    tree = ast.parse(raw)
    matched = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    check({node.name for node in matched} == names, 'R62_FOUR_FUNCTIONS')
    lines = raw.splitlines(keepends=True)
    for node in reversed(matched):
        lines[node.lineno-1:node.end_lineno] = [f'<R62:{node.name}>\n'.encode('ascii')]
    return b''.join(lines)


def writer_scope(source):
    tree = ast.parse(source)
    chosen = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and
              node.name in {'need', 'Refusal', 'canonical', 'Evidence'}]
    check(len(chosen) == 4, 'CC01_WRITER_SOURCE_EXACT')
    env = {'json': json, 'os': os}
    exec(compile(ast.Module(body=chosen, type_ignores=[]), '<frozen-CC01-Writer-methods-only>', 'exec'), env)
    return env, tree


def verdict(function):
    try:
        function()
    except RuntimeError as error:
        return error.args[0]
    return 'PASS'


def real_writer_control(env):
    canonical = env['canonical']
    context = {'run_id': 'f' * 64, 'fixture_scope': 'SYNTHETIC_CC01_A_COMPONENT'}
    fields = {'original_policy_hex': '', 'original_approval_hex': '', 'padding': ''}
    padding = 4096 - len(canonical(dict(context, **fields)))
    check(padding >= 0, 'FIXTURE_CONTEXT_SHAPE')
    fields['padding'] = 'p' * padding
    check(len(canonical(dict(context, **fields))) == 4096, 'FIXTURE_C_4096')
    p = b'\xef\xbb\xbf{"fixture":"policy"}'
    a = b'{"fixture":"approval"}\n'
    p += b' ' * (128000 - len(p) - len(a) - 1) + b'\n'
    check(len(p) + len(a) == 128000 and p.startswith(b'\xef\xbb\xbf') and p.endswith(b' \n'), 'FIXTURE_ORIGINAL_BYTES')
    value = {**fields, 'original_policy_hex': p.hex(), 'original_approval_hex': a.hex()}
    body = canonical(dict(context, **value))
    check(len(body) == 260096, 'EXPECTED_A_FILE_WIDTH')

    checks = []
    for name, cap in (('A_exact', len(body)), ('A_one_byte_short', len(body)-1)):
        directory = HERE / name
        directory.mkdir(exist_ok=False)
        path = directory / ARTIFACT
        charged = []
        operations = []

        def io(op, function, *arguments):
            operations.append(op)
            return function(*arguments)

        env['io'] = io
        writer = env['Evidence'].__new__(env['Evidence'])
        writer.context = context
        writer.caps = {ARTIFACT: cap}
        writer.records = {}
        writer.meter = SimpleNamespace(take=lambda resource, amount: charged.append((resource, amount)))
        with path.open('xb', buffering=0) as handle:
            writer.streams = {ARTIFACT: {'stream': handle, 'close_attempted': False}}
            first = verdict(lambda: writer.write(ARTIFACT, canonical(value)))
            second = None
            if name == 'A_exact':
                check(first == 'PASS' and handle.closed and writer.records[ARTIFACT]['protocol'] == 'CONFIRMED',
                      'REAL_LOCAL_A_WRITER_CONTRACT')
                second = verdict(lambda: writer.write(ARTIFACT, canonical(value)))
                check(second == 'ARTIFACT_ONCE' and charged == [('payload', 260096)] and
                      operations == ['write', 'write.flush', 'write.fsync', 'write.close'], 'REAL_LOCAL_A_NO_REWRITE_OR_EXTRA_CHARGE')
            else:
                check(first == 'ARTIFACT_CAPACITY_UNPROVEN' and not charged and not operations and not writer.records,
                      'REAL_LOCAL_SHORT_A_DENIED_BEFORE_WRITE')
        with path.open('rb', buffering=0) as handle:
            actual = handle.read(len(body) + 1)
        if name == 'A_exact':
            record = json.loads(actual)
            check(actual == body and bytes.fromhex(record['original_policy_hex']) == p and
                  bytes.fromhex(record['original_approval_hex']) == a, 'LOSSLESS_REAL_LOCAL_A_READBACK')
        else:
            check(not actual, 'SHORT_A_SLOT_MUST_BE_EMPTY')
        checks.append({'case': name, 'cap': cap, 'first': first, 'duplicate': second, 'payload_charges': charged,
                       'ordinary_file_operations': operations, 'physical_readback': ref(path, actual)})
    return checks


def metadata_boundary(env, tree):
    controller = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'controller')
    assignment = next(node for node in controller.body if isinstance(node, ast.Assign) and
                      isinstance(node.targets[0], ast.Name) and node.targets[0].id == 'archive_metadata_bytes')
    check(ast.literal_eval(assignment.value) == 0, 'CC01_COMPILED_M_IS_ZERO')
    statement = next(node for node in controller.body if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and
                     any(isinstance(arg, ast.Constant) and arg.value == 'CC01_METADATA_DOMAIN_EXCEEDED' for arg in node.value.args))
    code = compile(ast.Module(body=[statement], type_ignores=[]), '<counterfactual-R62-M-predicate>', 'exec')
    result = {}
    for width in (0, 4096, 4097):
        scope = {'need': env['need'], 'archive_metadata_bytes': width, 'metadata_limit': 4096}
        result[str(width)] = verdict(lambda: exec(code, scope))
    check(result == {'0':'PASS','4096':'PASS','4097':'CC01_METADATA_DOMAIN_EXCEEDED'}, 'R62_NUMERIC_M_GATE')
    return result


def matrix_support(old, ordinary, predicate, local):
    naming = [
        ('S_EXACT', 'COMPONENT_CONTROL', ['V496/admit_pair_128000', 'V496/S_128000_full', 'V602/A_exact']),
        ('S_ONE_OVER', 'COMPONENT_CONTROL', ['V496/admit_pair_128001', 'V496/policy_128001']),
        ('C_EXACT', 'COMPONENT_AND_REAL_LOCAL_ARTIFACT', ['V496/C_4096', 'V602/A_exact']),
        ('C_ONE_OVER', 'COMPONENT_CONTROL', ['V496/C_4097']),
        ('M_EXACT', 'CONDITIONAL_NUMERIC_ONLY', ['V602/M_4096']),
        ('M_ONE_OVER', 'CONDITIONAL_NUMERIC_ONLY', ['V602/M_4097']),
        ('LOSSLESS_BYTES', 'COMPONENT_AND_REAL_LOCAL_ARTIFACT', ['V496/raw_BOM_white_LF', 'V602/A_exact']),
        ('R59_WITNESS', 'COMPONENT_CONTROL', ['V498/r59_policy_1048576_approval_210']),
        ('BAD_PROFILE', 'COMPONENT_CONTROL', ['V496/profile_policy', 'V496/profile_certificate', 'V496/profile_type']),
        ('NO_DECISION_OR_BAD_SHA', 'COMPONENT_CONTROL', ['V496/decision_read_failure', 'V496/decision_content_mismatch', 'V497/actual_pinned_digest_mismatch']),
        ('TWO_SEVEN_BYTE_REFUSALS', 'COMPONENT_CONTROL', ['V497/A_shape', 'V497/B_shape']),
        ('CC02_UNAVAILABLE', 'COMPONENT_CONTROL', ['V497/A_shape', 'V498/writer_prefix_unknown']),
        ('UNCONFIRMED_WRITER_PREFIX', 'COMPONENT_CONTROL', ['V498/writer_prefix_unknown', 'V498/writer_before_receipt']),
        ('READ_OR_WRITE_RESULT_UNKNOWN', 'COMPONENT_CONTROL', ['V497/policy_read_failure', 'V497/approval_read_failure', 'V498/writer_close_error']),
        ('A_OR_R6_ONE_BYTE_SHORT', 'COMPONENT_AND_REAL_LOCAL_ARTIFACT', ['V496/artifact_one_byte_short', 'V496/joint_payload_one_byte_short', 'V602/A_one_byte_short']),
        ('WITNESS_AND_PEER_RESERVATION', 'COMPONENT_ONLY_JOINT_BH_OPEN', ['V496/witness_reserve_exact', 'V496/witness_reserve_one_over', 'V496/witness_unknown']),
        ('NULL_RESOURCES', 'COMPONENT_CONTROL', ['V498/eight_null_resources']),
        ('ONE_PAYLOAD', 'REAL_LOCAL_ARTIFACT', ['V602/A_exact']),
        ('FROZEN_OTHER_SOURCE', 'STATIC_BYTE_COMPARISON', ['V602/masked_four_function_bytes_equal']),
    ]
    allowable = {f'{rev}/{key}' for rev, data in ordinary.items() for key in data['cases']}
    allowable.update(f'V602/M_{size}' for size in predicate)
    allowable.update(f"V602/{row['case']}" for row in local)
    allowable.add('V602/masked_four_function_bytes_equal')
    check(len(old) == len(naming) == 19 and all(row['execution_status'] == 'NOT_RUN' for row in old), 'HISTORICAL_MATRIX_UNCHANGED')
    return [{'archived_case': archived['case'], 'archived_execution_status': archived['execution_status'],
             'row': name, 'current_evidence_type': mode, 'support': refs}
            for archived, (name, mode, refs) in zip(old, naming, strict=True)
            if set(refs) <= allowable]


def main():
    old_ref = pinned(BASE.parent / '2026-11-18_r62/R62_PATCH_AND_STATIC_PROOF.json', 18402,
                     '57620c3dbd4ad915f959a5680456cc51545dd6993834ccbce22d1c59aa3c5a3a')
    old = json.loads(locked(old_ref))
    previous = old['source_artifacts']
    frozen = locked(previous['source'])
    check(locked(previous['after']) == frozen, 'R62_DRIVER_CURRENT_MATCH')
    earlier = locked(previous['before'])
    names = {row['function'] for row in previous['changed_functions']}
    check(len(names) == 4 and masked(frozen, names) == masked(earlier, names), 'R62_UNCHANGED_OUTSIDE_FOUR_FUNCTIONS')
    bound = {
        'V496': pinned(BASE / 'G2_V496_CC01_BOUNDARY_SCOPE_CORRECTION_COMPONENT_V1/stdout.raw', 4558, '091e6abcd9d409fc93a7b662b0d67e5cff2e0908781b97e033bf640159d061f4'),
        'V497': pinned(BASE / 'G2_V497_CC01_ACTUAL_WRITER_AND_ERROR_COMPONENT_V1/stdout.raw', 3637, '54bf4cdd9f1adc8779150617d0654ab2efe9057896bf48f31d52932336ee15ed'),
        'V498': pinned(BASE / 'G2_V498_CC01_ERROR_STATES_AND_R59_COMPONENT_V1/stdout.raw', 3104, 'dc98cc57116e1aaba9389cf1840966d0ccc2cafc847a4e5e7eac0d3dee5deaf3'),
    }
    ordinary = {key: json.loads(locked(value)) for key, value in bound.items()}
    check(ordinary['V496']['formal_native_starts'] == ordinary['V497']['formal_starts'] ==
          ordinary['V498']['formal_starts'] == 0 and all(row['source_sha256'] == previous['source']['sha256']
              for row in ordinary.values()), 'ARCHIVED_COMPONENTS_ONLY')
    env, tree = writer_scope(frozen)
    predicate = metadata_boundary(env, tree)
    local = real_writer_control(env)
    rows = matrix_support(old['static_matrix'], ordinary, predicate, local)
    check(len(rows) == 19, 'R62_MATRIX_SCOPE_COMPLETE_FOR_EVIDENCE_CROSSWALK')
    result = {'schema':'g2-v602-CC01-original-19-row-boundary-evidence/1',
              'state':'CC01_19_CASE_EVIDENCE_CROSSWALK_AND_REAL_LOCAL_WRITER_CONTROLS',
              'historical_static_matrix':old_ref,'current_frozen_source':previous['source'],
              'masked_four_function_bytes_equal':True,'archived_component_sources':bound,'matrix':rows,
              'actual_local_writer_controls':local,'actual_driver_M_value':0,'counterfactual_Numeric_M_boundary':predicate,
              'old_R62_matrix_heading_STATUS_UNCHANGED':'NOT_RUN',
              'formal_matrix_run':False,'joint_B_H':'OPEN','formal_approved_R6_R7':None,
              'new_formal_roles':0,'formal_native_starts':0,'protected_writes':0,
              'scope':'frozen four-function references, prior memory-only evidence and isolated new ordinary local artifacts only'}
    out = HERE / 'CC01_matrix.actual.json'
    with out.open('x',encoding='utf-8',newline='\n') as handle:
        json.dump(result,handle,ensure_ascii=False,indent=2); handle.write('\n')
    print(json.dumps({'state':result['state'],'rows':len(rows),'actual_A_bytes':260096,
                      'C':4096,'S':128000,'formal_native_starts':0}))


if __name__ == '__main__':
    main()
