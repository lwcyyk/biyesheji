"""Apply the authenticated deadline reader and rebuild the unpublished chain."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PRIOR = BASE / 'G2_V605_R8_BOUNDED_NATIVE_WAIT_V1'
ORDER = ('S', 'ROOT', 'Entry', 'issuer')


def reference(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def pinned(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f'CHANGED:{path.name}')
    return raw


def edits(relative, text, edit):
    nl = '\r\n' if '\r\n' in text else '\n'
    include = '#include "../g2_manifest_qpc_window_v1.h"' + nl + nl
    patch = lambda old, new: edit(text, old, new, relative)
    if relative == 'Entry/entry_candidate.c':
        start = 'static BOOL entry_run_formal_transition(void)'
        text = patch(start, include + start)
        text = patch('    C.deadline = C.epoch + G2_ENTRY_DEADLINE_SECONDS;'+nl+'    if (!entry_qualify_root_parent_handoff()) return FALSE;',
                     '    if (!g2_manifest_qpc_window(&C.mj,G2_QPC_ENTRY,&g2_entry_work_deadline) ||'+nl+
                     '        !entry_qualify_root_parent_handoff()) return FALSE;')
        text = patch('&g2_root_providers, C.epoch + G2_ENTRY_WORK_SECONDS,',
                     '&g2_root_providers, g2_entry_work_deadline,')
        return patch('    C.epoch = now();'+nl+'    if (C.issue[0]) goto finish;',
                     '    C.epoch = now();'+nl+'    C.start_qpc = C.last_qpc;'+nl+'    if (C.issue[0]) goto finish;')
    if relative == 'ROOT/root_candidate.c':
        marker = 'static BOOL root_receive_qualified_S_release(const G2RootReleaseAuthority *authority)'
        text = patch(marker, include + marker)
        text = patch('    g2_entry_work_deadline=C.epoch+90.0;'+nl+'    g2_entry_work_window_enabled=TRUE;',
                     '    if(!g2_entry_work_window_enabled) return fail("ROOT_R8_WINDOW_REQUIRED_BEFORE_RELEASE",0);')
        text = patch('C.start_qpc=C.last_qpc;C.deadline=C.epoch+120;',
                     'C.start_qpc=C.last_qpc;C.deadline=C.epoch+120;g2_entry_work_deadline=C.epoch+90;')
        text = patch('!load_manifest(argv[2],digest)||!(root_binding_check||root_inspect?root_configure():root_configure_guarded())||!root_prepare(FALSE))goto finish;',
                     '!load_manifest(argv[2],digest))goto finish;'+nl+
                     ' if(!root_binding_check&&!root_inspect){'+nl+
                     '  if(!g2_manifest_qpc_window(&C.mj,G2_QPC_ROOT,&g2_entry_work_deadline))goto finish;'+nl+
                     '  g2_entry_work_window_enabled=TRUE;'+nl+' }'+nl+
                     ' if(!(root_binding_check||root_inspect?root_configure():root_configure_guarded())||!root_prepare(FALSE))goto finish;')
        return patch('while(!C.child.terminal&&now()<C.epoch+90){if(root_wait(1000,C.epoch+90))',
                     'while(!C.child.terminal&&now()<g2_entry_work_deadline){if(root_wait(1000,g2_entry_work_deadline))')
    if relative == 'S/supervisor_candidate.c':
        marker = 'static BOOL tick(LARGE_INTEGER*q)'
        text = patch(marker, 'static double g2_s_manifest_collection_until;'+nl+marker)
        text = patch('#define NATIVE_STORAGE_BYTES (sizeof(C)+',
                     '#define NATIVE_STORAGE_BYTES (sizeof(C)+sizeof(g2_s_manifest_collection_until)+')
        text = patch('if(now()>C.deadline){C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}',
                     '{double sampled=now();'+nl+
                     '  if(sampled>C.deadline||(!C.tail&&g2_s_manifest_collection_until>0.0&&sampled>=g2_s_manifest_collection_until)){'+nl+
                     '   C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}}')
        text = patch(' until=C.epoch+115;', ' until=C.formal?g2_s_manifest_collection_until:C.epoch+115;')
        marker = 'static BOOL configure(void)'
        text = patch(marker, include + marker)
        return patch('!load_manifest(argv[2],digest)||!configure()||!common_sources()||!root_prepare(component))goto finish;',
                     '!load_manifest(argv[2],digest))goto finish;'+nl+
                     ' if(C.formal){'+nl+
                     '  g2_s_manifest_collection_until=C.epoch+115;'+nl+
                     '  if(!g2_manifest_qpc_window(&C.mj,G2_QPC_SUPERVISOR,&g2_s_manifest_collection_until))goto finish;'+nl+
                     ' }'+nl+' if(!configure()||!common_sources()||!root_prepare(component))goto finish;')
    return text


def main():
    previous_path = PRIOR / 'build_chain.actual.json'
    previous_raw = pinned(previous_path, 'f0f1e9cf63b9f80fefc72f5555fcf3da698f8941e2cffa7e46f9b20aac7a1d89')
    previous = json.loads(previous_raw)
    v606 = BASE / 'G2_V606_R8_CROSS_RUNTIME_CLOCK_V1' / 'clock.actual.json'
    v606_raw = pinned(v606, 'd8a58d3d1debf1e1123a100fef07fcb58c593abe43aaba09c2cc193314fbe1c7')
    helper_path = BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1' / 'build_chain.py'
    helper_raw = pinned(helper_path, '14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d')
    helper = {'__file__': str(helper_path), '__name__': 'g2_build_functions'}
    exec(compile(helper_raw, str(helper_path), 'exec'), helper)
    build_from, create, record = helper['build'], helper['create'], helper['record']
    exact, one, width = helper['pinned'], helper['swap_once'], helper['swap_define_number']
    native = previous['builds']
    old_names = {role: Path(native[role]['binary']['path']).name for role in ORDER}
    old_names['Observer'] = Path(previous['Observer']['path']).name
    new_names = {role: one(name, 'v605', 'v607', 'ROLE_NAME') for role, name in old_names.items()}
    helper['SOURCE_DIRS'] = {role: Path(native[role]['source']['path']).parent for role in ORDER}
    helper['BUILD_FILES'] = dict.fromkeys(ORDER, 'build.actual.json')
    helper['NEW_NAMES'] = new_names
    for role, folder in helper['SOURCE_DIRS'].items():
        if json.loads((folder / 'build.actual.json').read_bytes()) != native[role]:
            raise ValueError(f'UNEXPECTED_BUILD_ARGUMENTS:{role}')

    candidate = HERE / 'CANDIDATE'
    candidate.mkdir()
    rows = [row['candidate'] for row in previous['isolated_sources']] + [previous['shared_wait_header']]
    headers = {}
    for name in ('g2_qpc_window_v1.h', 'g2_manifest_qpc_window_v1.h'):
        raw = (HERE / name).read_bytes()
        create(candidate / name, raw)
        headers[name] = reference(candidate / name, raw)
    builds, sources = {}, []

    def stage(row):
        prior = Path(row['path'])
        rel = prior.relative_to(PRIOR / 'CANDIDATE')
        raw = exact(row)
        new = candidate / rel
        if row == previous['Observer']:
            new = candidate / new_names['Observer']
        new.parent.mkdir(exist_ok=True)
        text = raw.decode('utf-8')
        for role, name in old_names.items():
            text = text.replace(name, new_names[role])
        if rel.as_posix() in ('ROOT/g2_s36_reference_v1.h', 'Entry/entry_candidate.c'):
            target, macro = ('S', 'G2_FIXED_S_BYTES') if rel.parts[0] == 'ROOT' else ('ROOT', 'G2_ROOT_BYTES')
            old, updated = native[target]['binary'], builds[target]['binary']
            text = one(text, old['sha256'], updated['sha256'], rel.name)
            text = width(text, macro, old['bytes'], updated['bytes'])
        if rel.as_posix() == 'issuer/issuer_role_images_v1.inc':
            for target in ('Entry', 'ROOT', 'S'):
                old, updated = native[target]['binary'], builds[target]['binary']
                text = one(text, f'{old["bytes"]}ULL, "{old["sha256"]}"',
                           f'{updated["bytes"]}ULL, "{updated["sha256"]}"', rel.name)
        text = edits(rel.as_posix(), text, one)
        raw_new = text.encode('utf-8')
        if row == previous['P'] and raw_new != raw:
            raise ValueError('P_BYTES_CHANGED')
        create(new, raw_new)
        sources.append({'baseline': row, 'candidate': reference(new, raw_new), 'changed': raw_new != raw})

    for row in rows:
        if Path(row['path']).parent == PRIOR / 'CANDIDATE':
            stage(row)
    for role in ORDER:
        for row in rows:
            if Path(row['path']).parent == PRIOR / 'CANDIDATE' / role:
                stage(row)
        builds[role] = build_from(role, candidate / role / Path(native[role]['source']['path']).name)
    if len(sources) != len(rows):
        raise ValueError('STAGED_SOURCE_SET')

    fixture = HERE / 'clock_window_fixture.c'
    exe = HERE / 'clock_window_fixture.exe'
    compiler = native['S']['args']
    args = [compiler[0], '/nologo', '/TC', '/std:c11', '/W4', '/WX', '/MT']
    args.extend(arg for arg in compiler if arg.startswith('/IC:'))
    args.extend(['/Fo' + str(exe.with_suffix('.obj')), str(fixture), '/link'])
    args.extend(arg for arg in compiler if arg.startswith('/LIBPATH:'))
    args.append('/OUT:' + str(exe))
    compiled = subprocess.run(args, cwd=HERE, capture_output=True, timeout=45, check=False)
    create(HERE / 'fixture.compiler.stdout.raw', compiled.stdout)
    create(HERE / 'fixture.compiler.stderr.raw', compiled.stderr)
    compiled.check_returncode()
    run = subprocess.run([str(exe)], cwd=HERE, capture_output=True, timeout=8, check=False)
    create(HERE / 'fixture.stdout.raw', run.stdout)
    create(HERE / 'fixture.stderr.raw', run.stderr)
    run.check_returncode()
    fixture_result = json.loads(run.stdout)
    if fixture_result['cases'] != 9 or not fixture_result['pass'] or run.stderr:
        raise ValueError('QPC_WINDOW_FIXTURE_NOT_PROVEN')

    observer = candidate / new_names['Observer']
    p = candidate / Path(previous['P']['path']).name
    compile(observer.read_bytes(), str(observer), 'exec')
    record(HERE / 'build_chain.actual.json', {
        'schema': 'g2-v607-native-manifest-clock-chain/1', 'state': 'COMPILED_MANIFEST_DEADLINE_CONSUMERS_ONLY',
        'baseline': reference(previous_path, previous_raw), 'V606': reference(v606, v606_raw),
        'scope': reference(HERE / 'SCOPE.md', (HERE / 'SCOPE.md').read_bytes()), 'isolated_sources': sources,
        'headers': headers, 'builds': builds, 'P': reference(p, p.read_bytes()),
        'Observer': reference(observer, observer.read_bytes()),
        'fixture': {'result': fixture_result, 'source': reference(fixture, fixture.read_bytes()),
                    'receipt': reference(HERE / 'fixture.stdout.raw', run.stdout), 'compiler': args,
                    'binary': reference(exe, exe.read_bytes())},
        'success_path_incremental_clock_queries_per_consuming_role': 1,
        'formal_clock_authority_bound': False, 'formal_R8_approved': None,
        'qualified_for_dispatch': False, 'protected_publications': 0, 'production_role_starts': 0,
        'formal_native_starts': 0, 'formal_native_remaining': 1})


if __name__ == '__main__':
    main()
