"""Check the candidate's extracted methods on local unnamed empty Job objects."""
import ast
from contextlib import ExitStack
import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
EXPECTED_FLAGS = 0x2000 | 0x8 | 0x100 | 0x200
PROCESS_COMMIT = 64 << 20
TREE_COMMIT = 128 << 20


class BasicLimits(ct.Structure):
    _fields_ = [('prefix', ct.c_ubyte * 16), ('flags', wt.DWORD),
                ('middle', ct.c_ubyte * 20), ('active', wt.DWORD), ('suffix', ct.c_ubyte * 20)]


class ExtendedLimits(ct.Structure):
    _fields_ = [('basic', BasicLimits), ('io', ct.c_ubyte * 48)] + [
        (name, ct.c_size_t) for name in ('process_memory', 'job_memory', 'peak_process', 'peak_job')]


class Accounting(ct.Structure):
    _fields_ = [('times', ct.c_ubyte * 32)] + [(name, wt.DWORD) for name in
                 ('page_faults', 'total_processes', 'active_processes', 'total_terminated')]


def need(condition, label):
    if not condition:
        raise ValueError(label)


def isolated_methods(reference):
    path = Path(reference['path'])
    raw = path.read_bytes()
    need((len(raw), sha256(raw).hexdigest()) == (reference['bytes'], reference['sha256']), 'P_SOURCE_BINDING')
    tree = ast.parse(raw)
    native = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'Native')
    wanted = {'inner_job_limits', 'job', 'verify_job'}
    methods = [node for node in native.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
    need({node.name for node in methods} == wanted, 'P_EXTRACTED_METHODS')
    scope = {'ctypes': ct, 'need': need}
    exec(compile(ast.Module(body=methods, type_ignores=[]), '<isolated-P-inner-job-methods>', 'exec'), scope)
    return type('LocalJobFixture', (), {name: scope[name] for name in wanted})


def kernel_calls():
    kernel = ct.WinDLL('kernel32', use_last_error=True)
    declarations = {
        'CreateJobObjectW': ([ct.c_void_p, wt.LPCWSTR], wt.HANDLE),
        'SetInformationJobObject': ([wt.HANDLE, ct.c_int, ct.c_void_p, wt.DWORD], wt.BOOL),
        'QueryInformationJobObject': ([wt.HANDLE, ct.c_int, ct.c_void_p, wt.DWORD, ct.POINTER(wt.DWORD)], wt.BOOL),
        'CloseHandle': ([wt.HANDLE], wt.BOOL),
    }
    calls = {}
    for name, (types, result) in declarations.items():
        method = getattr(kernel, name)
        method.argtypes = types
        method.restype = result
        calls[name] = method
    return calls


def main():
    proof = json.loads((HERE / 'source_and_rebinding.actual.json').read_bytes())
    fixture_type = isolated_methods(proof['candidate'])
    calls = kernel_calls()
    meter = {name: 0 for name in calls}
    attempts = []
    closed = []
    fixtures = fixture_type()
    fixtures.EXT = ExtendedLimits
    approved = {'per_role': {role: {'commit_bytes': n << 20} for role, n in
                             (('P', 32), ('H_s', 48), ('L_s', 64), ('W_s', 48))},
                'tree_commit_bytes': TREE_COMMIT}
    fixtures.policy = {'resources': [{}, {}, {}, {}, {'approved_limit': approved}]}

    def issue(name, *args):
        meter[name] += 1
        value = calls[name](*args)
        if not value:
            raise ct.WinError(ct.get_last_error())
        return value

    def finish(handle):
        issue('CloseHandle', handle)
        closed.append(True)

    with ExitStack() as held:
        def open_empty():
            handle = issue('CreateJobObjectW', None, None)
            held.callback(finish, handle)
            return handle

        def good(name, *args, capture=None):
            value = open_empty() if name == 'CreateJobObjectW' else issue(name, *args)
            if capture is not None:
                capture(value)
            return value

        def assert_empty(handle):
            info, returned = Accounting(), wt.DWORD()
            issue('QueryInformationJobObject', handle, 1, ct.byref(info), ct.sizeof(info), ct.byref(returned))
            need(returned.value == ct.sizeof(info) and info.total_processes == info.active_processes == 0,
                 'FIXTURE_JOB_HAS_MEMBERS')

        def read_limits(handle):
            info, returned = ExtendedLimits(), wt.DWORD()
            issue('QueryInformationJobObject', handle, 9, ct.byref(info), ct.sizeof(info), ct.byref(returned))
            return {'width': returned.value, 'flags': info.basic.flags, 'active_limit': info.basic.active,
                    'process_commit': info.process_memory, 'tree_commit': info.job_memory}

        fixtures.good = good
        fixtures.adopt = lambda handle, label, kind: need(kind == 'Job' and handle, 'OWNED_EMPTY_JOB')

        for label, active in (('R', 3), ('O', 2), ('I', 1)):
            handle = fixtures.job(label, active)
            assert_empty(handle)
            fixtures.verify_job(handle, active)
            attempts.append({'case': f'exact_{label}', 'candidate': 'PASS', 'actual_readback': read_limits(handle)})

        for label, flags, commit_limit, tree_limit in (
            ('missing_tree_flag', EXPECTED_FLAGS ^ 0x200, PROCESS_COMMIT, TREE_COMMIT),
            ('missing_process_flag', EXPECTED_FLAGS ^ 0x100, PROCESS_COMMIT, TREE_COMMIT),
            ('different_process_commit', EXPECTED_FLAGS, PROCESS_COMMIT // 2, TREE_COMMIT),
            ('different_tree_commit', EXPECTED_FLAGS, PROCESS_COMMIT, TREE_COMMIT // 2),
        ):
            handle = open_empty()
            submitted = ExtendedLimits()
            submitted.basic.flags, submitted.basic.active = flags, 3
            submitted.process_memory, submitted.job_memory = commit_limit, tree_limit
            issue('SetInformationJobObject', handle, 9, ct.byref(submitted), ct.sizeof(submitted))
            assert_empty(handle)
            facts = read_limits(handle)
            try:
                fixtures.verify_job(handle, 3)
            except ValueError as error:
                need(str(error) == 'JOB_LIMITS_CHANGED', 'WRONG_READBACK_REFUSAL')
                attempts.append({'case': label, 'candidate': str(error), 'actual_readback': facts})
            else:
                raise ValueError(f'{label}: candidate accepted unexpected kernel reply')

        snapshot = dict(meter)
        approved['per_role']['W_s']['commit_bytes'] = 1 << 64
        try:
            fixtures.job('I', 1)
        except ValueError as error:
            need(str(error) == 'INNER_JOB_LIMIT_APPROVAL_WIDTH' and meter == snapshot,
                 'WIDTH_CHECK_OCCURRED_AFTER_OS_API')
        else:
            raise ValueError('Out-of-width fixture was accepted')

    need(len(closed) == meter['CreateJobObjectW'] == meter['CloseHandle'] == 7, 'EMPTY_JOB_CLOSURE')
    result = {'schema': 'g2-v589-empty-inner-Job-readback/1', 'state': 'PASS_ACTUAL_EMPTY_JOB_READBACK_CONTROLS',
              'candidate': proof['candidate'], 'cases': attempts, 'observed_job_members': 0,
              'WIDTH_CHECK_BEFORE_OS_API': True, 'named_OS_calls': meter, 'empty_job_objects_closed': len(closed),
              'formal_native_starts': 0, 'formal_subject_created': 0, 'protected_writes': 0,
              'scope': 'one ordinary fixture with own unnamed empty Job objects; no nested assignments or measured whole-tree enforcement'}
    with (HERE / 'empty_job_readback.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': result['state'], 'kernel_cases': len(attempts), 'named_OS_calls': meter,
                      'empty_job_objects_closed': len(closed), 'formal_native_starts': 0}))


if __name__ == '__main__':
    main()
