"""Compile V605 in the normal worktree against the pinned V590 build chain."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PRIOR = BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1'
PROOF = BASE / 'G2_V604_R8_WAIT_REQUEST_BOUNDARY_V1' / 'R8_wait_boundary.actual.json'
ORDER = ('S', 'ROOT', 'Entry', 'issuer')
HEADER = 'g2_bounded_native_wait_v1.h'


def need(condition, label):
    if not condition:
        raise ValueError(label)


def reference(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def read_source(row):
    path = Path(row['path'])
    need(path.is_relative_to(PRIOR), 'SOURCE_OUTSIDE_V590')
    raw = path.read_bytes()
    need(reference(path, raw) == row, f'V590_SOURCE_CHANGED:{path.name}')
    return raw


def checked_bytes(path, expected):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == expected, f'CHANGED:{path.name}')
    return raw


def replace_once(text, old, new):
    need(text.count(old) == 1, f'PATCH_SITE:{old[:100]}')
    return text.replace(old, new, 1)


def wait_edits(role, text):
    line_break = '\r\n' if '\r\n' in text else '\n'
    include = f'#include "../{HEADER}"{line_break}{line_break}'
    if role == 'S':
        signature = 'static BOOL wait_terminal(DWORD milliseconds){'
        text = replace_once(text, signature, include + 'static BOOL wait_terminal(DWORD milliseconds,double cutoff){')
        text = replace_once(text, '(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(C.process,milliseconds))',
                            'g2_wait_original_until(C.process,cutoff,milliseconds)')
        text = replace_once(text, 'wait_terminal(1000)', 'wait_terminal(1000,until)')
        return replace_once(text, 'wait_terminal((DWORD)((C.deadline-now())>5?5000:0))',
                            'wait_terminal((DWORD)((C.deadline-now())>5?5000:0),C.deadline)')
    if role == 'ROOT':
        signature = 'static BOOL root_wait(DWORD ms){'
        text = replace_once(text, signature, include + 'static BOOL root_wait(DWORD ms,double cutoff){')
        text = replace_once(text, '(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(C.process,ms))',
                            'g2_wait_original_until(C.process,cutoff,ms)')
        text = replace_once(text, 'root_wait(1000)', 'root_wait(1000,C.epoch+90)')
        return replace_once(text, 'root_wait((DWORD)((C.deadline-now())>5?5000:0))',
                            'root_wait((DWORD)((C.deadline-now())>5?5000:0),C.deadline)')
    need(role == 'issuer', 'WAIT_EDIT_ROLE')
    text = replace_once(text, '#include "source_preparation.c"', '#include "source_preparation.c"' + line_break + include.rstrip())
    text = replace_once(text, '(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(entry_live.original.hProcess,1000))',
                        'g2_wait_original_until(entry_live.original.hProcess,issuer_work_deadline,1000)')
    return replace_once(text, '(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(entry_live.original.hProcess,100))',
                        'g2_wait_original_until(entry_live.original.hProcess,issuer_end_deadline,100)')


def main():
    prior_record = PRIOR / 'build_chain.actual.json'
    prior_raw = checked_bytes(prior_record, 'efd32f5aee20c4d07d4e5b12e553ad37e0b7ea6456d5795e8e3acc0245aed121')
    prior = json.loads(prior_raw)
    proof_raw = checked_bytes(PROOF, '52564227b63be0dfaf3c7ea69f48040930ee4915cab43dc6326644766734d141')
    build_source = PRIOR / 'build_chain.py'
    build_raw = checked_bytes(build_source, '14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d')
    helper = {'__file__': str(build_source), '__name__': 'v590_build_functions'}
    exec(compile(build_raw, str(build_source), 'exec'), helper)
    predecessor = prior['builds']
    previous_names = {role: Path(predecessor[role]['binary']['path']).name for role in ORDER}
    previous_names['Observer'] = Path(prior['Observer']['path']).name
    new_names = {role: name.replace('v590', 'v605') for role, name in previous_names.items()}
    need(all(new_names[role] != name for role, name in previous_names.items()), 'SUCCESSOR_BASENAMES')
    build_records = {role: Path(predecessor[role]['source']['path']).with_name('build.actual.json') for role in ORDER}
    for role, path in build_records.items():
        raw = path.read_bytes()
        need(json.loads(raw) == predecessor[role], f'PREVIOUS_BUILD_MISMATCH:{role}')
    helper['SOURCE_DIRS'] = {role: path.parent for role, path in build_records.items()}
    helper['BUILD_FILES'] = {role: path.name for role, path in build_records.items()}
    helper['NEW_NAMES'] = new_names
    create, record = helper['create'], helper['record']
    binaries = {}
    staged = []
    candidate = HERE / 'CANDIDATE'
    candidate.mkdir()

    def rebind_text(relative, text):
        for role, name in previous_names.items():
            text = text.replace(name, new_names[role])
        if relative.as_posix() in ('S/supervisor_candidate.c', 'ROOT/root_candidate.c', 'issuer/live_issuer.c'):
            text = wait_edits(relative.parts[0], text)
        if relative.as_posix() in ('ROOT/g2_s36_reference_v1.h', 'Entry/entry_candidate.c'):
            target, macro = ('S', 'G2_FIXED_S_BYTES') if relative.parts[0] == 'ROOT' else ('ROOT', 'G2_ROOT_BYTES')
            old, new = predecessor[target]['binary'], binaries[target]['binary']
            text = replace_once(text, old['sha256'], new['sha256'])
            text = helper['swap_define_number'](text, macro, old['bytes'], new['bytes'])
        if relative.as_posix() == 'issuer/issuer_role_images_v1.inc':
            for target in ('S', 'ROOT', 'Entry'):
                old, new = predecessor[target]['binary'], binaries[target]['binary']
                text = replace_once(text, f'{old["bytes"]}ULL, "{old["sha256"]}"',
                                    f'{new["bytes"]}ULL, "{new["sha256"]}"')
        return text

    def stage(row):
        raw = read_source(row)
        rel = Path(row['path']).relative_to(PRIOR / 'CANDIDATE')
        result = raw if row == prior['P'] else rebind_text(rel, raw.decode('utf-8')).encode('utf-8')
        folder = (candidate / rel).parent
        folder.mkdir(exist_ok=True)
        output = folder / new_names['Observer'] if row == prior['Observer'] else candidate / rel
        create(output, result)
        staged.append({'baseline': row, 'candidate': reference(output, result), 'changed': result != raw})
        return output

    files = [row['candidate'] for row in prior['isolated_sources']]
    top = [row for row in files if Path(row['path']).parent == PRIOR / 'CANDIDATE']
    for row in top:
        stage(row)
    header_raw = (HERE / HEADER).read_bytes()
    create(candidate / HEADER, header_raw)
    for role in ORDER:
        for row in files:
            if Path(row['path']).parent == PRIOR / 'CANDIDATE' / role:
                stage(row)
        source = candidate / role / Path(predecessor[role]['source']['path']).name
        binaries[role] = helper['build'](role, source)
    p = stage(prior['P'])
    observer = candidate / new_names['Observer']
    observer_raw = observer.read_bytes()
    compile(observer_raw, str(observer), 'exec')
    fixture = HERE / 'wait_fixture.c'
    fixture_exe = HERE / 'wait_fixture.exe'
    compiler_args = predecessor['S']['args']
    compiler = [compiler_args[0], '/nologo', '/TC', '/std:c11', '/W4', '/WX', '/MT']
    compiler.extend(arg for arg in compiler_args if arg.startswith('/IC:'))
    compiler.extend(['/Fo' + str(HERE / 'wait_fixture.obj'), str(fixture), '/link'])
    compiler.extend(arg for arg in compiler_args if arg.startswith('/LIBPATH:'))
    compiler.extend(['kernel32.lib', '/OUT:' + str(fixture_exe)])
    built = subprocess.run(compiler, cwd=HERE, capture_output=True, timeout=45, check=False)
    create(HERE / 'fixture.compiler.stdout.raw', built.stdout)
    create(HERE / 'fixture.compiler.stderr.raw', built.stderr)
    need(built.returncode == 0, f'WAIT_FIXTURE_BUILD:{built.returncode}')
    run = subprocess.run([str(fixture_exe)], cwd=HERE, capture_output=True, timeout=10, check=False)
    create(HERE / 'fixture.stdout.raw', run.stdout)
    create(HERE / 'fixture.stderr.raw', run.stderr)
    need(run.returncode == 0 and not run.stderr, f'WAIT_FIXTURE_EXIT:{run.returncode}')
    cases = json.loads(run.stdout)
    need(cases['pass'] is True and cases['cases'] == 7 and cases['native_wait_calls'] == 5,
         'WAIT_FIXTURE_POSTCONDITION')
    record(HERE / 'build_chain.actual.json', {
        'schema': 'g2-v605-native-bounded-wait-chain/1', 'state': 'COMPILED_UNPUBLISHED_R8_WAIT_REQUESTS',
        'baseline': reference(prior_record, prior_raw), 'V604': reference(PROOF, proof_raw),
        'scope': reference(HERE / 'SCOPE.md', (HERE / 'SCOPE.md').read_bytes()), 'isolated_sources': staged,
        'shared_wait_header': reference(candidate / HEADER, header_raw), 'builds': binaries,
        'P': reference(p, p.read_bytes()), 'Observer': reference(observer, observer_raw),
        'fixture': {'receipt': reference(HERE / 'fixture.stdout.raw', run.stdout), 'result': cases,
                    'source': reference(fixture, fixture.read_bytes()), 'compiler_args': compiler,
                    'exit': run.returncode, 'binary': reference(fixture_exe, fixture_exe.read_bytes())},
        'per_replaced_wait_incremental_clock_and_native_calls': 0,
        'candidate_windows_and_aggregate_call_volume_certified': False,
        'qualified_for_dispatch': False, 'protected_publications': 0, 'production_role_starts': 0,
        'formal_native_starts': 0, 'formal_native_remaining': 1})


if __name__ == '__main__':
    main()
