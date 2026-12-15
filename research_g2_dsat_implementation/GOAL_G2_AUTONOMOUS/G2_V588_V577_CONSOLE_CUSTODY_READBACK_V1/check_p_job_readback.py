"""Replay the frozen P Job readback predicate with synthetic fixed-width replies."""
import ast
import ctypes as ct
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
P = Path(r'D:\G2-CC02-FormalHostCode-V1\g2_native_job_zip_control_v13.py')
P_SHA = 'bf3c8a8e4526ac73984fec5f70c7889f800e8bbddd24adacfc19b7fa4b449958'
EXPECTED_FLAGS = 0x2000 | 0x8 | 0x100 | 0x200
MAX_UINTPTR = (1 << (8 * ct.sizeof(ct.c_size_t))) - 1


class BasicReply(ct.Structure):
    _fields_ = [('prefix', ct.c_ubyte * 16), ('flags', ct.c_uint32),
                ('middle', ct.c_ubyte * 20), ('active', ct.c_uint32), ('suffix', ct.c_ubyte * 20)]


class ExtendedReply(ct.Structure):
    _fields_ = [('basic', BasicReply), ('io', ct.c_ubyte * 48)] + [
        (name, ct.c_size_t) for name in ('process_memory', 'job_memory', 'peak_process', 'peak_job')]


def need(condition, label):
    if not condition:
        raise ValueError(label)


def check_exact(info, returned, active, process_commit, tree_commit):
    """Candidate readback rule, examined only against local memory replies."""
    need(type(process_commit) is int and type(tree_commit) is int and
         0 < process_commit <= MAX_UINTPTR and 0 < tree_commit <= MAX_UINTPTR,
         'JOB_MEMORY_APPROVAL_WIDTH')
    need(returned == ct.sizeof(info) and info.basic.active == active and info.basic.flags == EXPECTED_FLAGS
         and info.process_memory == process_commit and info.job_memory == tree_commit, 'JOB_LIMITS_CHANGED')


def extract(raw):
    tree = ast.parse(raw)
    native = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'Native')
    init = next(node for node in native.body if isinstance(node, ast.FunctionDef) and node.name == '__init__')
    job = next(node for node in native.body if isinstance(node, ast.FunctionDef) and node.name == 'job')
    verify = next(node for node in native.body if isinstance(node, ast.FunctionDef) and node.name == 'verify_job')
    defined = next(node.value for node in init.body if isinstance(node, ast.Assign) and
                   isinstance(node.targets[0], ast.Name) and node.targets[0].id == 'EXT')
    width = ast.literal_eval(defined.args[1])
    fields = {ast.literal_eval(k): ast.literal_eval(v.elts[0])
              for k, v in zip(defined.args[2].keys, defined.args[2].values, strict=True)}
    need(width == ct.sizeof(ExtendedReply) == 144 and fields['process_memory'] == ExtendedReply.process_memory.offset
         and fields['job_memory'] == ExtendedReply.job_memory.offset, 'FROZEN_EXT_LAYOUT')
    caller_sites = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Call) and
                    isinstance(node.func, ast.Attribute) and node.func.attr == 'verify_job']
    need(len(caller_sites) == 3, 'FROZEN_INNER_JOB_SCOPE')
    scope = {'ctypes': ct, 'need': need}
    exec(compile(ast.Module(body=[verify], type_ignores=[]), '<frozen-P-verify-job-only>', 'exec'), scope)
    return scope['verify_job'], {'job_submit': job.lineno, 'job_readback': verify.lineno, 'R_O_I_call_sites': caller_sites}


def verdict(callback):
    try:
        callback()
    except ValueError as error:
        return str(error)
    return 'PASS'


def main():
    with P.open('rb', buffering=0) as handle:
        raw = handle.read(99553)
    need(len(raw) == 99552 and sha256(raw).hexdigest() == P_SHA, 'FROZEN_P_SOURCE_CHANGED')
    verify, lines = extract(raw)
    pc, jc = 64 << 20, 128 << 20
    cases = [
        ('exact_R', 3, 3, EXPECTED_FLAGS, pc, jc, 144, 'PASS', 'PASS'),
        ('exact_O', 2, 2, EXPECTED_FLAGS, pc, jc, 144, 'PASS', 'PASS'),
        ('exact_I', 1, 1, EXPECTED_FLAGS, pc, jc, 144, 'PASS', 'PASS'),
        ('missing_job_commit_flag', 3, 3, EXPECTED_FLAGS ^ 0x200, pc, jc, 144, 'PASS', 'JOB_LIMITS_CHANGED'),
        ('missing_process_commit_flag', 2, 2, EXPECTED_FLAGS ^ 0x100, pc, jc, 144, 'PASS', 'JOB_LIMITS_CHANGED'),
        ('missing_active_limit_flag', 1, 1, EXPECTED_FLAGS ^ 0x8, pc, jc, 144, 'PASS', 'JOB_LIMITS_CHANGED'),
        ('different_process_commit', 3, 3, EXPECTED_FLAGS, pc * 2, jc, 144, 'PASS', 'JOB_LIMITS_CHANGED'),
        ('different_tree_commit', 3, 3, EXPECTED_FLAGS, pc, jc * 2, 144, 'PASS', 'JOB_LIMITS_CHANGED'),
        ('short_reported_width', 3, 3, EXPECTED_FLAGS, pc, jc, 128, 'PASS', 'JOB_LIMITS_CHANGED'),
        ('unexpected_active_count', 3, 2, EXPECTED_FLAGS, pc, jc, 144, 'JOB_LIMITS_CHANGED', 'JOB_LIMITS_CHANGED'),
        ('breakaway_flag', 3, 3, EXPECTED_FLAGS | 0x800, pc, jc, 144, 'JOB_LIMITS_CHANGED', 'JOB_LIMITS_CHANGED'),
    ]
    outputs = []
    for label, expected, active, flags, process_memory, job_memory, width, old_expected, new_expected in cases:
        reply = ExtendedReply()
        reply.basic.flags, reply.basic.active = flags, active
        reply.process_memory, reply.job_memory = process_memory, job_memory

        def fill(name, handle, kind, target, size, returned):
            need((name, handle, kind, size) == ('QueryInformationJobObject', 19, 9, 144), 'UNEXPECTED_STUB_CALL')
            ct.memmove(target, ct.byref(reply), size)
            ct.cast(returned, ct.POINTER(ct.c_uint32)).contents.value = width

        legacy = verdict(lambda: verify(SimpleNamespace(EXT=ExtendedReply, good=fill), 19, expected))
        corrected = verdict(lambda: check_exact(reply, width, expected, pc, jc))
        need((legacy, corrected) == (old_expected, new_expected), f'Fixture expectation changed: {label}')
        outputs.append({'case': label, 'legacy': legacy, 'candidate': corrected, 'limit_flags': flags,
                        'process_commit': process_memory, 'job_commit': job_memory, 'reported_width': width})

    result = {'schema': 'g2-v588-native-P-inner-job-R5-readback-audit/1',
              'state': 'P_R_O_I_READBACK_PREDICATE_GAP_REPRODUCED',
              'source': {'path': str(P), 'bytes': len(raw), 'sha256': P_SHA}, 'source_lines': lines,
              'ext_width': ct.sizeof(ExtendedReply), 'cases': outputs,
              'legacy_false_accept_count': sum(row['legacy'] == 'PASS' and row['candidate'] != 'PASS' for row in outputs),
              'proof_scope': 'one frozen predicate with fixed-width replies in memory; no Windows job API invoked',
              'related_scopes': ['the external G and Y have their own exact limit readback predicates',
                                  'P makes separate original-handle terminal lifetime observations for known descendants',
                                  'the nested readback test does not establish actual Job behavior or whole-process-tree memory enforcement'],
              'formal_approved_R5': None, 'formal_native_starts': 0, 'source_changes': 0}
    with (HERE / 'P_nested_R5_readback.simulation.actual.json').open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'state': result['state'], 'cases': len(outputs), 'legacy_false_accept_count': result['legacy_false_accept_count'],
                      'formal_native_starts': 0}))


if __name__ == '__main__':
    main()
