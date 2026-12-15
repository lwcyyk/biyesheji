"""Verify compiled references and stage a manifest without publishing or launching."""
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PROTECTED = Path(r'D:\G2-CC02-FormalHostCode-V1')
OLD_NAMES = ('g2_native_job_zip_control_v13.py', 'g2_native_outer_entry_v572.exe',
             'g2_native_supervisor_v572.exe', 'g2_native_entry_authority_v572.exe',
             'g2_native_source_issuer_v572.exe', 'g2_native_live_observer_v574.py')
CHECKS = {'S': (('P', 'ROOT', 'issuer'), ('P',)), 'ROOT': (('S', 'Entry', 'issuer'), ('S',)),
          'Entry': (('Entry', 'ROOT', 'issuer'), ('ROOT',)),
          'issuer': (('Entry', 'ROOT', 'S', 'issuer'), ('Entry', 'ROOT', 'S'))}


def ensure(condition, label):
    if not condition:
        raise ValueError(label)


def read_checked(entry):
    path = Path(entry['path'])
    with path.open('rb', buffering=0) as handle:
        raw = handle.read(entry['bytes'] + 1)
    ensure(len(raw) == entry['bytes'] and sha256(raw).hexdigest() == entry['sha256'], f'CHANGED_OBJECT:{path.name}')
    return raw


def as_ref(path):
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def write(path, record):
    with path.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(record, out, ensure_ascii=False, indent=2)
        out.write('\n')


def main():
    build_path = HERE / 'build_chain.actual.json'
    build = json.loads(build_path.read_bytes())
    ensure(build['state'] == 'COMPILED_UNPUBLISHED_REBOUND_CHAIN' and not build['qualified_for_dispatch'], 'BUILD_SCOPE')
    roles = {role: row['binary'] for role, row in build['builds'].items()}
    roles.update(P=build['P'], Observer=build['Observer'])
    names = {role: Path(entry['path']).name for role, entry in roles.items()}
    flags = {}
    for role, (paths, digests) in CHECKS.items():
        binary = read_checked(roles[role])
        flags[role] = {'wide_leaf_names': {other: names[other].encode('utf-16-le') in binary for other in paths},
                       'ascii_source_digests': {other: roles[other]['sha256'].encode('ascii') in binary for other in digests},
                       'stale_leaf_names': [leaf for leaf in OLD_NAMES if
                                            leaf.encode('ascii') in binary or leaf.encode('utf-16-le') in binary]}
        ensure(all(flags[role]['wide_leaf_names'].values()) and all(flags[role]['ascii_source_digests'].values())
               and not flags[role]['stale_leaf_names'], f'PE_SOURCE_BINDINGS:{role}')
        ensure(build['builds'][role]['exit'] == 0 and '/W4' in build['builds'][role]['args'] and
               '/WX' in build['builds'][role]['args'], f'COMPILE_FLAGS:{role}')

    observer = read_checked(roles['Observer']).decode('utf-8')
    ensure(not any(leaf in observer for leaf in OLD_NAMES) and names['issuer'] in observer and
           "Path(self.entry_birth['image'])==Path(self.sources['Entry']['path'])" in observer,
           'OBSERVER_STALE_BINDINGS')
    p = read_checked(roles['P']).decode('utf-8')
    ensure(names['P'] in p and not any(leaf in p for leaf in OLD_NAMES), 'P_SELF_NAME')
    for source in build['isolated_sources']:
        read_checked(source['baseline'])
        read_checked(source['candidate'])
    old_pub = json.loads((BASE / 'G2_V575_ACTUAL_PUBLICATION_ACCEPTANCE_V1.json').read_bytes())
    old_by_role = {row['role']: row for row in old_pub['code_objects']}
    for row in old_by_role.values():
        ensure(row['same_original_handle'] and row['eof'] and row['original_closed'], 'OLD_PUBLICATION_SCOPE')
    old_sizes = {role: row['bytes'] for role, row in old_by_role.items()}
    old_sizes['P'] = 99552
    size_delta = {role: row['bytes'] - old_sizes[role] for role, row in roles.items()}
    ensure(size_delta == {'S': 0, 'ROOT': 0, 'Entry': 0, 'issuer': 0, 'P': 762, 'Observer': 0}, 'FIXED_IMAGE_WIDTH_DELTA')

    objects = []
    for role in ('P', 'S', 'ROOT', 'Entry', 'issuer', 'Observer'):
        expected = PROTECTED / names[role]
        ensure(expected.parent == PROTECTED and not expected.exists(), f'TARGET_ALREADY_EXISTS:{role}')
        objects.append({'role': role, 'staging_source': roles[role], 'proposed_leaf': str(expected),
                        'published_volume_fileid': None, 'published_acl_readback': None,
                        'mode_proposed': 'CREATE_NEW'})
    report = {'schema': 'g2-v590-P14-unpublished-binding-and-publication-manifest/1',
              'state': 'PASS_STATIC_NEW_CHAIN_COMPILED_PUBLICATION_NOT_ISSUED',
              'compiler_build': as_ref(build_path), 'PE_expected_literals': flags, 'objects': objects,
              'candidate_bytes': sum(item['staging_source']['bytes'] for item in objects),
              'width_delta_vs_frozen_V575_plus_P13': size_delta,
              'source_and_failure_bounds': 'OPEN_FOR_COMPLETE_ACTUAL_DISPATCH',
              'protected_publications': 0, 'publication_dispatched': False, 'new_subject_starts': 0,
              'formal_native_starts': 0, 'formal_native_remaining': 1, 'qualified_for_dispatch': False,
              'limits': ['compiled-reference and preserved-source checks, no runtime authority implication',
                         'no actual File IDs or ACLs for future objects until original publication and independent readback',
                         'complete recipe, actual protected sources and full resource vector must bind this same build']}
    write(HERE / 'publication_manifest.staged.json', report)
    print(json.dumps({'state': report['state'], 'candidate_objects': len(objects), 'candidate_bytes': report['candidate_bytes'],
                      'expected_PE_names': sum(len(value['wide_leaf_names']) for value in flags.values()),
                      'expected_PE_digests': sum(len(value['ascii_source_digests']) for value in flags.values())}))


if __name__ == '__main__':
    main()
