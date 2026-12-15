"""Derive a stricter read-only admission predicate without importing the supervisor."""
import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OLD = BASE / 'G2_V544_R47_RUNTIME_FLOOR_ADMISSION_CANDIDATE_V1/run_dsat_poison28_supervisor_r544.py'
TARGET = HERE / 'run_dsat_poison28_supervisor_r585.py'
NEW_METHOD = '''    def require_runtime_read_floor(self, files):
        limits = self.io.limits
        require(self.io.phase == "PRE_QPC_COST" and limits is not None,
                "RUNTIME_READ_FLOOR_PHASE")
        requested_floor = 0
        returned_so_far = 0
        returned_admission_floor = 0
        attempts_floor = 0
        for item in files:
            path = Path(item["path"])
            size = item["bytes"]
            is_system = path in SYSTEM_RUNTIME_IMAGES
            identity_bytes = 48 if is_system else 0
            requested_floor += size + 1 + int(size % 65536 != 0) + 2 * identity_bytes
            # The EOF request returns zero, but ExplicitIO tests its byte against
            # the current returned total before it calls ReadFile through FileIO.
            returned_admission_floor = max(returned_admission_floor, returned_so_far + identity_bytes + size + 1)
            returned_so_far += size + 2 * identity_bytes
            returned_admission_floor = max(returned_admission_floor, returned_so_far)
            # Each component has an existence query; lstat and symlink checks are
            # conditional. Charge only unavoidable named operations in this gate.
            path_visits = 1 + len(path.parents)
            fixed_file_attempts = 6 + (4 if is_system else 0)
            body_and_eof_attempts = (size + 65535) // 65536 + 1
            attempts_floor += path_visits + fixed_file_attempts + body_and_eof_attempts
        prior = self.io.totals.get("PRE_QPC_COST", {})
        require(prior.get("read_requested", 0) + requested_floor <= limits["read_requested_bytes"]
                and prior.get("read_returned", 0) + returned_admission_floor <= limits["read_returned_bytes"]
                and prior.get("attempts", 0) + attempts_floor <= limits["io_attempts"],
                "RUNTIME_SOURCE_READ_FLOOR_EXCEEDS_APPROVAL")
'''


def check(condition, label):
    if not condition:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def replace_method(raw):
    lines = raw.decode('utf-8').splitlines(keepends=True)
    before = ast.parse(raw)
    validator = next(n for n in before.body if isinstance(n, ast.ClassDef) and n.name == 'PolicyValidator')
    old = next(n for n in validator.body if isinstance(n, ast.FunctionDef) and n.name == 'require_runtime_read_floor')
    source = ''.join(lines[:old.lineno - 1]) + NEW_METHOD + ''.join(lines[old.end_lineno:])
    name = 'run_dsat_poison28_supervisor_r544.py'
    check(source.count(name) == 1, 'R47_SUPERVISOR_LEAF_ANCHOR')
    source = source.replace(name, TARGET.name)
    after = ast.parse(source)

    def unchanged_tree(tree):
        for node in tree.body:
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == 'SUPERVISOR':
                node.value = ast.Constant(None)
            if isinstance(node, ast.ClassDef) and node.name == 'PolicyValidator':
                node.body = [n for n in node.body if not (isinstance(n, ast.FunctionDef) and
                             n.name == 'require_runtime_read_floor')]
        return ast.dump(tree)

    check(unchanged_tree(before) == unchanged_tree(after), 'UNEXPECTED_R47_SOURCE_DELTA')
    compile(source, str(TARGET), 'exec')
    return source.encode('utf-8')


def method_from(raw, system_paths):
    tree = ast.parse(raw)
    parent = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'PolicyValidator')
    method = next(n for n in parent.body if isinstance(n, ast.FunctionDef) and n.name == 'require_runtime_read_floor')

    def require(condition, label):
        if not condition:
            raise ValueError(label)

    scope = {'Path': Path, 'SYSTEM_RUNTIME_IMAGES': system_paths, 'require': require}
    exec(compile(ast.Module(body=[method], type_ignores=[]), '<isolated-floor-predicate>', 'exec'), scope)
    return scope[method.name]


def admitted(method, files, caps, prior):
    ledger = SimpleNamespace(phase='PRE_QPC_COST', limits=caps, totals={'PRE_QPC_COST': prior})
    try:
        method(SimpleNamespace(io=ledger), files)
    except ValueError as error:
        check(str(error) == 'RUNTIME_SOURCE_READ_FLOOR_EXCEEDS_APPROVAL', 'UNEXPECTED_REFUSAL')
        return False
    return True


def main():
    raw = OLD.read_bytes()
    origin = ref(OLD, raw)
    check(origin['sha256'] == '46f759e6072289770cc344e1a6e37541b8e2bacb5a57521fa1f3489069206c39', 'V544_SOURCE_CHANGED')
    corrected = replace_method(raw)
    local = r'D:\research\synthetic.bin'
    system = r'C:\Windows\System32\catalogue_example.dll'
    old = method_from(raw, {Path(system)})
    new = method_from(corrected, {Path(system)})
    prior = {'attempts': 5, 'read_requested': 7, 'read_returned': 4}
    one = [{'path': local, 'bytes': 1}]
    mixed = [{'path': system, 'bytes': 65536}, {'path': local, 'bytes': 1}]
    cases = [
        ('old_accepts_aligned_read_before_eof_account', one,
         {'read_requested_bytes': 9, 'read_returned_bytes': 6, 'io_attempts': 16}, True, False),
        ('old_ignores_predebited_eof_return_ceiling', one,
         {'read_requested_bytes': 10, 'read_returned_bytes': 5, 'io_attempts': 16}, True, False),
        ('old_omits_open_stat_and_close_attempts', one,
         {'read_requested_bytes': 10, 'read_returned_bytes': 6, 'io_attempts': 15}, True, False),
        ('exact_ordinary_row', one,
         {'read_requested_bytes': 10, 'read_returned_bytes': 6, 'io_attempts': 16}, True, True),
        ('exact_system_then_ordinary', mixed,
         {'read_requested_bytes': 65643, 'read_returned_bytes': 65638, 'io_attempts': 32}, True, True),
    ]
    results = []
    for label, files, caps, legacy, expected in cases:
        old_value = admitted(old, files, caps, prior)
        new_value = admitted(new, files, caps, prior)
        check((old_value, new_value) == (legacy, expected), f'Predicate case failed: {label}')
        results.append({'case': label, 'old': old_value, 'corrected': new_value, 'caps': caps})

    with TARGET.open('xb') as handle:
        handle.write(corrected)
    report = {'schema': 'g2-v585-r47-floor-source-correction/1', 'state': 'SOURCE_ONLY_NECESSARY_FLOOR_TIGHTENED',
              'source': ref(TARGET, corrected), 'predecessor': origin, 'changes': ['pre-QPC necessary source floor',
                  'future protected leaf name'], 'predicate_controls': results, 'control_scope': 'isolated source predicate',
              'formal_28_54_runs': 0, 'protected_publications': 0, 'eligible_for_dispatch': False}
    with (HERE / 'floor_correction.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': report['state'], 'predicate_controls': len(results), 'source_bytes': len(corrected),
                      'sha256': report['source']['sha256']}))


if __name__ == '__main__':
    main()
