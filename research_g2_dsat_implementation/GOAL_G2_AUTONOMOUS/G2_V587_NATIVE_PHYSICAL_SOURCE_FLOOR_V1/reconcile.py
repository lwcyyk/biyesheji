"""Join recorded physical source identities and price the existing Native read routes."""
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ISSUER = BASE / 'G2_V574_LIVE_ISSUER_CONTROLLER_V1' / 'FROZEN_V5' / 'ISSUER'
REFERENCE = 32 * 1024 * 1024


def check(condition, label):
    if not condition:
        raise ValueError(label)


def pinned(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as source:
        raw = source.read(reference['bytes'] + 1)
    check(len(raw) == reference['bytes'] and sha256(raw).hexdigest() == reference['sha256'],
          f'Changed bound record: {path.name}')
    return raw


def bound(path, size, digest):
    return {'path': str(path), 'bytes': size, 'sha256': digest}


def doc(reference):
    return json.loads(pinned(reference))


def facts(row):
    identity = row['identity']
    check(re.fullmatch('[0-9a-f]{48}', identity) and re.fullmatch('[0-9a-f]{64}', row['sha256'])
          and type(row['bytes']) is int and row['bytes'] > 0, 'SOURCE_RECORD_SHAPE')
    return {'path': row['path'], 'identity': identity, 'bytes': row['bytes'], 'sha256': row['sha256']}


def physical_catalogue(rows):
    by_id = {}
    seen_names = set()
    for value in rows:
        row = facts(value)
        name = row['path'].casefold()
        check(row['identity'] not in by_id and name not in seen_names, 'DUPLICATE_IN_OWNER_CATALOGUE')
        by_id[row['identity']] = row
        seen_names.add(name)
    return by_id


def evidence_match(left, right):
    return left['identity'] == right['identity'] and left['path'].casefold() == right['path'].casefold() and all(
        left[key] == right[key] for key in ('bytes', 'sha256'))


def source_tariff(rows, length):
    values = list(rows)
    return {'objects': len(values), 'body_bytes': sum(row['bytes'] for row in values),
            'eof_requests': len(values), 'file_read_requested_bytes': sum(row['bytes'] + 1 for row in values),
            'ReadFile_calls': sum((row['bytes'] + length - 1) // length + 1 for row in values)}


def latent_group(rows):
    return {'objects': len(rows), 'body_bytes': sum(row['bytes'] for row in rows),
            'file_read_requested_bytes': sum(row['bytes'] + 1 for row in rows)}


def main():
    v584_ref = bound(BASE / 'G2_V584_PARTIAL_ACCEPTANCE_V1.json', 2455,
                     'bdebae18d15e6fbe66faafd4608c7ee5779f4ff30f2bf8f0cda24a37295086ad')
    v575_ref = bound(BASE / 'G2_V575_ACTUAL_PUBLICATION_ACCEPTANCE_V1.json', 6724,
                     'f0f5745842a4ae23b6ae41992c1a067b8d6f3a17bec2f001d4f6a6dcf5552c95')
    v576_ref = bound(BASE / 'G2_V576_OBSERVER_RUNTIME_SOURCE_PROFILE_V1/native_catalog.reconciliation.actual.json', 4489,
                     '03ad21f190b69f020749ced0b3dc05208e18d01b0359f0c1bfa4093c9f76c27c')
    old_price_ref = bound(BASE / 'G2_V576_OBSERVER_RUNTIME_SOURCE_PROFILE_V1/source_request.comparison.json', 697,
                          '07a20f0044cb6476e6ea154aa5d78ed1c9b153977b5bcc6e66fdab8c1434efa1')
    manager_record = doc(v584_ref)
    package = doc(manager_record['package'])
    plan = doc(package['inputs'])
    fixture = doc(manager_record['manager_binding_actual'])
    check(not plan['dispatch_enabled'] and fixture['formal_native_starts'] == 0 and
          fixture['source_count'] == plan['runtime_source_count'] == len(plan['runtime_sources']) == 166,
          'V584_SCOPE_AND_COUNT')
    manager = physical_catalogue(plan['runtime_sources'])
    published = doc(v575_ref)
    protected_roles = [row for row in published['code_objects'] if row['role'] in {'issuer', 'Entry', 'ROOT', 'S'}]
    check(len(protected_roles) == 4 and all(row['same_original_handle'] and row['eof'] and row['original_closed']
                                            for row in protected_roles), 'V575_PUBLICATION_SCOPE')
    providers = doc(v576_ref)
    header = pinned(providers['catalog']).decode('ascii')
    matches = re.findall(r'\{L"([^"]+)", "([0-9a-f]{48})", (\d+), "([0-9a-f]{64})"\}', header)
    declaration = [{'path': path.replace('\\\\', '\\'), 'identity': identity, 'bytes': int(size), 'sha256': digest}
                   for path, identity, size, digest in matches]
    recorded = physical_catalogue(providers['profile_matched'] + providers['absent_from_profile_freshly_read'])
    check(len(declaration) == len(recorded) == 11 and all(evidence_match(row, recorded[row['identity']])
                                                        for row in declaration), 'ISSUER_PROVIDER_CATALOGUE_JOIN')

    role_ref = bound(ISSUER / 'issuer_role_images_v1.inc', 479,
                     'ceafdf92bd5efb8e81f4a2790f04027c2e6db46fc1cd254ddcf577ebf558c60b')
    declared_roles = re.findall(r'CODE_PATH L"\\\\([^\"]+)", (\d+)ULL, "([0-9a-f]{64})"',
                                pinned(role_ref).decode('ascii'))
    check({(Path(row['path']).name.casefold(), row['bytes'], row['sha256']) for row in protected_roles
           if row['role'] != 'issuer'} == {(name.casefold(), int(size), digest) for name, size, digest in declared_roles},
          'ISSUER_COMPILED_ROLE_CATALOGUE_JOIN')
    source_ref = bound(ISSUER / 'source_preparation.c', 13539,
                       '61468b75f90f0e8d7cd473a43553ad821124b2625ce8403acfe2cf59be780176')
    lease_ref = bound(BASE.parent.parent / 'auth-lifecycle/native/g2_source_lease_v1.h', 3096,
                      '225b0b88977c209d678b201b161a0212a552192cf7591b180ccf24c9976a4dab')
    loop = pinned(source_ref).decode('utf-8')
    lease = pinned(lease_ref).decode('utf-8')
    check(all(fragment in loop for fragment in ('issuer_pin_role(&prep.self', 'issuer_pin_role(pin,roles[i].path',
          'g2_source_lease_acquire(pin,g2_formal_providers[i].path', 'hash_handle(pin->handle')) and
          'hash_handle(lease->handle' in lease, 'ISSUER_READ_ROUTES')
    core_ref = bound(ISSUER / 'supervisor_candidate.c', 130308,
                     '41dab7ddc5ab107b8a3f63687001574aa24e087cf639d3218a27e16c3daadee6')
    core = pinned(core_ref).decode('utf-8')
    check('#define HASH_CHUNK 131072' in core and 'CALL_IO(O_READ,1,0,ReadFile(h,C.hash_buffer,1' in core,
          'ISSUER_EOF_AND_CHUNK')

    issuer = physical_catalogue(protected_roles + declaration)
    overlap_ids = manager.keys() & issuer.keys()
    for identity in overlap_ids:
        check(evidence_match(manager[identity], issuer[identity]), 'NATIVE_OVERLAP_IDENTITY_CONFLICT')
    overlaps = [issuer[identity] for identity in sorted(overlap_ids)]
    remaining = [issuer[identity] for identity in sorted(issuer.keys() - manager.keys())]
    check(len(issuer) == 15 and len(overlaps) == 12 and len(remaining) == 3, 'NATIVE_TWO_OWNER_CARDINALITY')
    check({row['identity'] for row in protected_roles} <= overlap_ids, 'CODE_OBJECTS_ALREADY_IN_MANAGER_CATALOGUE')
    two_owner = source_tariff(manager.values(), 65536)
    issuer_floor = source_tariff(issuer.values(), 131072)
    old = doc(old_price_ref)
    check(issuer_floor['file_read_requested_bytes'] == old['current_native_issuer_once_static_request_floor'],
          'V576_SOURCE_FLOOR_RECONCILIATION')
    check(two_owner['body_bytes'] == plan['runtime_body_bytes'] == fixture['source_body_bytes'], 'V584_BODY_JOIN')
    overlap = latent_group(overlaps)
    union = latent_group(list(manager.values()) + remaining)
    gross_requests = two_owner['file_read_requested_bytes'] + issuer_floor['file_read_requested_bytes']
    check(gross_requests - overlap['file_read_requested_bytes'] == union['file_read_requested_bytes'], 'NATIVE_UNION_MATH')
    observed = fixture['source_window_work_read_bytes']
    conditional = observed + issuer_floor['file_read_requested_bytes']
    metadata = observed - two_owner['file_read_requested_bytes']
    check(metadata >= 0, 'V584_DIFFERENT_READ_UNITS')

    result = {'schema': 'g2-v587-native-source-physical-floor/1',
              'state': 'NATIVE_CURRENT_SOURCE_ROUTE_JOINED_CONDITIONAL_SINGLE_PASS_ABOVE_REFERENCE',
              'evidence': {'V575': v575_ref, 'V584': v584_ref, 'V584_input': package['inputs'],
                           'V584_fixture': manager_record['manager_binding_actual'], 'V576_providers': v576_ref,
                           'V576_read_comparison': old_price_ref, 'issuer_role_refs': role_ref,
                           'issuer_read_source': source_ref, 'issuer_lease': lease_ref, 'issuer_read_core': core_ref},
              'manager_catalogue_fixed_read_floor': two_owner, 'issuer_catalogue_fixed_read_floor': issuer_floor,
              'intersecting_physical_objects': overlaps, 'issuer_only_physical_objects': remaining,
              'overlap_exact_paths_lengths_hashes': overlap,
              'two_owner_no_credit_file_read_requests': gross_requests,
              'ideal_single_body_and_eof_per_object': union,
              'reference_only_32_MiB': REFERENCE,
              'conditional_single_pass_file_request_gap': union['file_read_requested_bytes'] - REFERENCE,
              'conditional_no_credit_file_request_gap': gross_requests - REFERENCE,
              'V584_observed_guard_read_requests_including_metadata': observed,
              'V584_observed_extra_named_read_requests_above_file_floor': metadata,
              'conditional_guard_reads_plus_issuer_file_floor': conditional,
              'conditional_guard_plus_issuer_minus_overlap_floor_preserving_metadata': conditional - overlap['file_read_requested_bytes'],
              'formal_approved_R2': None, 'actual_formal_overrun': 'UNKNOWN', 'source_credit_granted': 0,
              'formal_native_starts': 0, 'formal_native_remaining': 1, 'new_subject_starts': 0,
              'excluded': ['current protected observer own guards and consumed-code/preinit proof',
                           'issuer contract, metadata and later role-specific source',
                           'Entry, ROOT, S and downstream actors, failure/terminal costs'],
              'scope': 'fixed full-file source catalogue routes only; overlap across archived observations is not live custody or hash authority'}
    with (HERE / 'native_source_floor.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': result['state'], 'gross_file_requests': gross_requests, 'union': union,
                      'single_pass_gap': result['conditional_single_pass_file_request_gap'],
                      'conditional_guard_plus_issuer_file_floor': conditional, 'formal_native_starts': 0}))


if __name__ == '__main__':
    main()
