"""Build the unpublished Native successor against the P v14 candidate."""
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import subprocess


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V572 = BASE / 'G2_V572_ROOT_S_ISSUER_BINDING_V1'
V573 = BASE / 'G2_V573_AUDIT_CORRECTIONS_V1'
V574 = BASE / 'G2_V574_LIVE_ISSUER_CONTROLLER_V1' / 'FROZEN_V5'
V589 = BASE / 'G2_V589_NATIVE_P_JOB_READBACK_CANDIDATE_V1'
PROTECTED = Path(r'D:\G2-CC02-FormalHostCode-V1')
OLD_NAMES = {'S': 'g2_native_supervisor_v572.exe', 'ROOT': 'g2_native_outer_entry_v572.exe',
             'Entry': 'g2_native_entry_authority_v572.exe', 'issuer': 'g2_native_source_issuer_v572.exe',
             'Observer': 'g2_native_live_observer_v574.py', 'P': 'g2_native_job_zip_control_v13.py'}
NEW_NAMES = {role: (leaf.replace('v572', 'v590').replace('v574', 'v590') if role != 'P' else
                   'g2_native_job_zip_control_v14.py') for role, leaf in OLD_NAMES.items()}
SOURCE_DIRS = {'S': V572 / 'S', 'ROOT': V572 / 'ROOT', 'Entry': V573 / 'ENTRY', 'issuer': V574 / 'ISSUER'}
SOURCE_FILES = {'S': 'supervisor_candidate.c', 'ROOT': 'root_candidate.c',
                'Entry': 'entry_candidate.c', 'issuer': 'live_issuer.c'}
BUILD_FILES = {'S': 'build.actual.json', 'ROOT': 'build.actual.json',
               'Entry': 'build.actual.json', 'issuer': 'build.final.actual.json'}


def need(condition, label):
    if not condition:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def pinned(entry):
    path = Path(entry['path'])
    with path.open('rb', buffering=0) as source:
        raw = source.read(entry['bytes'] + 1)
    need(ref(path, raw) == entry, f'CHANGED_PIN:{path.name}')
    return raw


def create(path, raw):
    with path.open('xb') as stream:
        stream.write(raw)


def record(path, data):
    create(path, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))


def known(path, size, digest):
    return {'path': str(path), 'bytes': size, 'sha256': digest}


def fix_leaf_names(text):
    for role, leaf in OLD_NAMES.items():
        text = text.replace(leaf, NEW_NAMES[role])
    return text


def swap_once(text, old, new, site):
    need(text.count(old) == 1, f'UNEXPECTED_PIN_COUNT:{site}')
    return text.replace(old, new)


def swap_define_number(text, label, before, after):
    pattern = rf'(^[ \t]*#define[ \t]+{label}[ \t]+){before}(?=[ULul \t\r\n]|$)'
    result, count = re.subn(pattern, lambda match: match.group(1) + str(after), text, flags=re.MULTILINE)
    need(count == 1, f'UNEXPECTED_WIDTH_PIN:{label}')
    return result


def pe_summary(binary):
    need(binary[:2] == b'MZ' and len(binary) > 512, 'PE_DOS_HEADER')
    offset = struct.unpack_from('<I', binary, 0x3C)[0]
    need(binary[offset:offset + 6] == b'PE\0\0\x64\x86', 'AMD64_PE_HEADER')
    optional = offset + 24
    need(struct.unpack_from('<H', binary, optional)[0] == 0x20B, 'PE64_OPTIONAL')
    return {'mapped_image_bytes': struct.unpack_from('<I', binary, optional + 56)[0],
            'stack_reserve': struct.unpack_from('<Q', binary, optional + 72)[0],
            'stack_commit': struct.unpack_from('<Q', binary, optional + 80)[0]}


def build(role, changed_source):
    output_dir = changed_source.parent
    prior_path = SOURCE_DIRS[role] / BUILD_FILES[role]
    prior_raw = prior_path.read_bytes()
    previous = json.loads(prior_raw)
    need(previous['exit'] == 0, f'BASELINE_BUILD_FAILED:{role}')
    args = [arg for arg in previous['args'] if not (arg.endswith('.c') or arg.startswith(('/Fo', '/OUT:')))]
    output = output_dir / NEW_NAMES[role]
    obj = output_dir / f'{role.lower()}.obj'
    point = args.index('/link')
    args[point:point] = ['/Fo' + str(obj), str(changed_source)]
    if '/showIncludes' not in args:
        args.insert(point, '/showIncludes')
    args.append('/OUT:' + str(output))
    need('/W4' in args and '/WX' in args and all(path.parent == output_dir for path in (obj, output)) and
         not obj.exists() and not output.exists(), f'BUILD_OUTPUT_SCOPE:{role}')
    done = subprocess.run(args, cwd=output_dir, capture_output=True, timeout=45, check=False)
    stdout = output_dir / 'compiler.stdout.raw'
    stderr = output_dir / 'compiler.stderr.raw'
    create(stdout, done.stdout)
    create(stderr, done.stderr)
    result = {'role': role, 'exit': done.returncode, 'args': args, 'prior_build': ref(prior_path, prior_raw),
              'source': ref(changed_source, changed_source.read_bytes()),
              'stdout': ref(stdout, done.stdout), 'stderr': ref(stderr, done.stderr)}
    if done.returncode:
        record(output_dir / 'build.actual.json', result)
        raise RuntimeError(f'{role}: compiler exit {done.returncode}; see {stdout.name} and {stderr.name}')
    raw = output.read_bytes()
    result['binary'] = ref(output, raw)
    result['PE'] = pe_summary(raw)
    result['future_protected_path'] = str(PROTECTED / output.name)
    record(output_dir / 'build.actual.json', result)
    print(json.dumps({'role': role, 'binary': result['binary'], 'PE': result['PE']}, ensure_ascii=True), flush=True)
    return result


def main():
    accept_p = json.loads((V589 / 'source_and_rebinding.actual.json').read_bytes())
    empty_jobs = json.loads((V589 / 'empty_job_readback.actual.json').read_bytes())
    need(accept_p['candidate'] == empty_jobs['candidate'] and empty_jobs['empty_job_objects_closed'] == 7,
         'P14_FIXTURE_BINDING')
    p_bytes = pinned(accept_p['candidate'])
    old_pub = json.loads(pinned(known(BASE / 'G2_V575_ACTUAL_PUBLICATION_ACCEPTANCE_V1.json', 6724,
                                    'f0f5745842a4ae23b6ae41992c1a067b8d6f3a17bec2f001d4f6a6dcf5552c95')))
    old = {row['role']: row for row in old_pub['code_objects']}
    old_p = accept_p['frozen_predecessor']['sha256']
    new_p = accept_p['candidate']['sha256']
    expected = {Path(row['source']['path']): row['source'] for row in accept_p['rebinding_order']}
    src_map = []
    builds = {}
    code = HERE / 'CANDIDATE'
    code.mkdir(exist_ok=False)
    create(code / NEW_NAMES['P'], p_bytes)

    def stage(old_path, new_path, transform):
        raw = pinned(expected[old_path]) if old_path in expected else old_path.read_bytes()
        text = raw.decode('utf-8')
        changed = transform(fix_leaf_names(text)).encode('utf-8')
        create(new_path, changed)
        src_map.append({'baseline': ref(old_path, raw), 'candidate': ref(new_path, changed), 'changed': raw != changed})

    def p_reference(text):
        return text.replace(old_p, new_p).replace('SOURCE_COMPONENT_FIXED_P13', 'SOURCE_COMPONENT_FIXED_P14')

    def scoped_transform(role, filename, text):
        text = p_reference(text)
        if role == 'ROOT' and filename == 'g2_s36_reference_v1.h':
            new = builds['S']['binary']
            text = swap_once(text, old['S']['sha256'], new['sha256'], 'ROOT_S_SHA')
            text = swap_define_number(text, 'G2_FIXED_S_BYTES', old['S']['bytes'], new['bytes'])
        if role == 'Entry' and filename == 'entry_candidate.c':
            new = builds['ROOT']['binary']
            text = swap_once(text, old['ROOT']['sha256'], new['sha256'], 'ENTRY_ROOT_SHA')
            text = swap_define_number(text, 'G2_ROOT_BYTES', old['ROOT']['bytes'], new['bytes'])
        if role == 'issuer' and filename == 'issuer_role_images_v1.inc':
            for target in ('Entry', 'ROOT', 'S'):
                new = builds[target]['binary']
                name = NEW_NAMES[target]
                before = f'{name}", {old[target]["bytes"]}ULL, "{old[target]["sha256"]}"'
                after = f'{name}", {new["bytes"]}ULL, "{new["sha256"]}"'
                text = swap_once(text, before, after, f'ISSUER_{target}_STAGED_OBJECT')
        return text

    for name in ('g2_bound_issuer_v1.h', 'g2_bound_issuer_types_v1.h'):
        stage(V572 / name, code / name, lambda value: value)
    for role in ('S', 'ROOT', 'Entry', 'issuer'):
        output = code / role
        output.mkdir(exist_ok=False)
        for source in sorted(SOURCE_DIRS[role].iterdir()):
            if source.suffix in {'.h', '.inc', '.c'}:
                stage(source, output / source.name,
                      lambda value, name=source.name: scoped_transform(role, name, value))
        builds[role] = build(role, output / SOURCE_FILES[role])
    observer = code / NEW_NAMES['Observer']
    stage(V574 / 'independent_observer.py', observer, lambda value: value)
    compile(observer.read_bytes(), str(observer), 'exec')

    prospective_paths = [PROTECTED / name for name in NEW_NAMES.values()]
    need(not any(path.exists() for path in prospective_paths), 'PROTECTED_SUCCESSOR_NAME_ALREADY_EXISTS')
    result = {'schema': 'g2-v590-native-P14-rebound-build/1', 'state': 'COMPILED_UNPUBLISHED_REBOUND_CHAIN',
              'isolated_sources': src_map, 'builds': builds,
              'P': ref(code / NEW_NAMES['P'], p_bytes), 'Observer': ref(observer, observer.read_bytes()),
              'prospective_protected_paths': [str(path) for path in prospective_paths],
              'protected_publications': 0, 'verification_role_starts': 0,
              'formal_native_starts': 0, 'formal_native_remaining': 1, 'qualified_for_dispatch': False}
    record(HERE / 'build_chain.actual.json', result)
    print(json.dumps({'state': result['state'], 'compiled_roles': list(builds), 'protected_publications': 0}), flush=True)


if __name__ == '__main__':
    main()
