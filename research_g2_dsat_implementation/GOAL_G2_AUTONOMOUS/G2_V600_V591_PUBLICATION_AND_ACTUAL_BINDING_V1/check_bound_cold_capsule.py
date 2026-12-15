"""Repeat the established definition-only cold control with the V591 physical objects."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import types


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V584 = BASE / 'G2_V584_MANAGED_CODEC_ADMISSION_V1'
V592 = BASE / 'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'


def need(condition, label):
    if not condition:
        raise ValueError(label)


def exact(path, size, digest):
    with path.open('rb', buffering=0) as handle:
        body = handle.read(size + 1)
    need(len(body) == size and sha256(body).hexdigest() == digest, f'BOUND_SOURCE:{path.name}')
    return body


def main():
    bind = json.loads(exact(V592 / 'actual_binding.json', 7439, '738ab67d5ca4557e9c55d50267dfea99e32e54447975e5618a1311cf96734196'))
    need(bind['state'] == 'ACTUAL_BINDING_SOURCE_ONLY' and not bind['dispatch_enabled'] and
         bind['candidate_attempt_remaining'] == bind['formal_native_starts'] == 0, 'COLD_CONTROL_NO_DISPATCH')
    previous = V584 / 'check_manager_binding.py'
    with previous.open('rb', buffering=0) as handle:
        baseline = handle.read(32769)
    need(len(baseline) <= 32768 and sha256(baseline).hexdigest() ==
         '04c50bb1133cfcf080ec1113f4d08d537339438e16b47d39525f7b356698602a', 'COLD_CONTROL_PREDECESSOR')
    text = baseline.decode('utf-8')

    def one(old, new):
        nonlocal text
        need(text.count(old) == 1, f'COLD_CONTROL_TEMPLATE:{old[:66]}')
        text = text.replace(old, new)

    one("DIRECTORY = BASE / 'G2_NATIVE_FORMAL_ATTEMPT_584'", "DIRECTORY = BASE / 'G2_NATIVE_FORMAL_ATTEMPT_592'")
    one("    package = json.loads((HERE / 'package.source.v1.json').read_bytes())", "    package = PACKAGE")
    one("'command_codec_count': len(codec_rows)", "'same_handle_authority_rows': len(codec_rows)")
    one("'schema': 'g2-v584-manager-source-custody-control/1'", "'schema': 'g2-v600-actual-published-source-cold-control/1'")
    one("(HERE / 'manager_binding.actual.json')", "(CONTROL_ROOT / 'managed_cold_binding.actual.json')")
    one("        check(all(not handle.closed for handle, _ in sources), 'CHECK_SOURCE_HANDLES_HELD')",
        "        check(len(sources) == 167 and len(codec_rows) == 8 and\n"
        "              all(not handle.closed for handle, _ in sources), 'CHECK_SOURCE_HANDLES_HELD')")
    plan_ref = bind['input']
    plan = json.loads(exact(Path(plan_ref['path']), plan_ref['bytes'], plan_ref['sha256']))
    package = {'inputs': plan_ref, 'manager': bind['manager_source'], 'driver': plan['driver']}
    require_roles = {row['role'] for row in bind['protected_objects'] if 'role' in row}
    # The actual-bound observation stores recorded File IDs and facts separately
    # from the plan's role map. The protected role list must be exactly six.
    need(not require_roles or len(require_roles) == 6, 'PROTECTED_FACT_ROLE_SHAPE')
    need(len({row['identity'] for row in bind['protected_objects']}) == len(plan['protected_role_objects']) == 6,
         'COLD_CONTROL_ACTUAL_FILE_IDS')
    control = types.ModuleType('_v600_bound_definition_control')
    control.__file__ = str(previous)
    control.__dict__.update(PACKAGE=package, CONTROL_ROOT=HERE)
    exec(compile(ast.parse(text), str(previous), 'exec'), control.__dict__)
    control.main()


if __name__ == '__main__':
    main()
