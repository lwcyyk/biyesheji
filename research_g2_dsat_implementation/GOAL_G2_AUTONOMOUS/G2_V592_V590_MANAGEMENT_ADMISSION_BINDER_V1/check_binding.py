"""Exercise the source rebinding and fail-closed posture with memory-only identity rows."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

import bind_published_sources as binder


HERE = Path(__file__).resolve().parent


def require(condition, label):
    if not condition:
        raise ValueError(label)


def main():
    _, inputs, manager, old, links = binder.frozen_plans()
    entries = inputs['entries']
    current = []
    for index, entry in enumerate(entries, 1):
        source = entry['frozen_source']
        current.append({'role': entry['role'], 'path': entry['protected_target'], 'identity': f'1234567800{index:038x}',
                        'bytes': source['bytes'], 'sha256': source['sha256'], 'owner': 'S-1-5-32-544',
                        'descriptor_sha256': binder.CODE_DESCRIPTOR, 'ordinary_maximum': 1179817,
                        'directory': False, 'eof': True})
    published = [{**row, 'same_original_handle': True, 'original_closed': True} for row in current]
    independent = deepcopy(current)
    bound = binder.bind_plan(old, entries, published, independent, current)
    require(bound['runtime_source_count'] == 167 and bound['runtime_body_bytes'] == 42803529,
            'MODEL_RUNTIME_BODY_COUNT')
    require(not bound['dispatch_enabled'] and bound['candidate_attempt_remaining'] == 0 and
            all(value is None for value in bound['formal_approved_resources'].values()), 'MODEL_ADMISSION_REMAINS_CLOSED')
    raw = (json.dumps(bound, ensure_ascii=True, indent=2) + '\n').encode('ascii')
    model_ref = binder.ref(HERE / 'IN_MEMORY_MODEL_NOT_WRITTEN.json', raw)
    derived = binder.derive_manager(manager, model_ref)
    require(b'g2_native_source_issuer_v590.exe' in derived and b'g2_native_entry_authority_v590.exe' in derived,
            'MODEL_ACTUAL_PROCESS_EXPECTATIONS')
    require(b"len(guards) == 8" in derived and b"MANAGEMENT_SUCCESSOR_ADMISSION" in derived,
            'MODEL_SAME_HANDLE_AUTHORITY_GATES')

    def change_readback_id(p, r, a):
        r[0]['identity'] = '0' * 48

    def change_current_descriptor(p, r, a):
        a[1]['descriptor_sha256'] = '0' * 64

    def omit_original_close(p, r, a):
        p[2]['original_closed'] = False

    def alias_file_ids(p, r, a):
        for rows in (p, r, a):
            rows[3]['identity'] = rows[2]['identity']

    def reuse_old_id(p, r, a):
        old_root = next(row['identity'] for row in old['observer_source_records'] if row['role'] == 'ROOT')
        for rows in (p, r, a):
            rows[2]['identity'] = old_root

    def wrong_p_hash(p, r, a):
        for rows in (p, r, a):
            rows[0]['sha256'] = '1' * 64

    scenarios = [
        ('same_bytes_different_FileID', change_readback_id, 'BINDER_PUBLICATION_OR_READBACK_OBJECT_MISMATCH'),
        ('changed_descriptor_on_current_object', change_current_descriptor, 'BINDER_OBJECT_REFERENCE_OR_AUTHORITY'),
        ('original_close_unknown', omit_original_close, 'BINDER_ORIGINAL_OBJECT_RECORD'),
        ('two_roles_share_one_FileID', alias_file_ids, 'BINDER_PROTECTED_TARGET_ALIAS'),
        ('stale_ROOT_FileID', reuse_old_id, 'BINDER_OLD_IMAGE_ID_REUSE'),
        ('wrong_P_digest', wrong_p_hash, 'BINDER_OBJECT_REFERENCE_OR_AUTHORITY'),
    ]
    checks = []
    for name, perturb, expected in scenarios:
        p, r, a = deepcopy(published), deepcopy(independent), deepcopy(current)
        perturb(p, r, a)
        try:
            binder.bind_plan(old, entries, p, r, a)
        except ValueError as error:
            require(str(error) == expected, f'MODEL_UNEXPECTED_REJECTION:{name}:{error}')
            checks.append({'case': name, 'result': str(error)})
        else:
            raise ValueError(f'MODEL_FALSE_ACCEPT:{name}')
    read_bytes = bound['runtime_body_bytes'] + bound['runtime_source_count']
    require(read_bytes - (old['runtime_body_bytes'] + old['runtime_source_count']) == 100315,
            'P_HOLD_READ_DELTA')
    result = {'schema': 'g2-v592-FileID-source-binding-model/1', 'state': 'PASS_LOCKED_BINDING_SIMULATION',
              'checked_source_packages': links, 'positive_runtime_objects_in_memory': 167,
              'P_source_file_read_plus_eof_delta': 100315,
              'V592_runtime_body_plus_EOF_conditional': read_bytes,
              'negative_cases': checks, 'derived_manager_memory_sha256': sha256(derived).hexdigest(),
              'simulated_FileIDs_written_to_actual_plan': False, 'actual_bound_plan_created': False,
              'dispatch_enabled': False, 'formal_native_starts': 0}
    with (HERE / 'binding_model.actual.json').open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'state': result['state'], 'negative_cases': len(checks), 'runtime_objects': 167,
                      'actual_bound_plan_created': False, 'formal_native_starts': 0}))


if __name__ == '__main__':
    main()
