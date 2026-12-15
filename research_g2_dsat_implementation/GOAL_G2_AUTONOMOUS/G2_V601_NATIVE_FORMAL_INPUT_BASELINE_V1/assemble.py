"""Bind the observed six physical images to a non-dispatchable qualification baseline."""
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
R32 = 32 * 1024 * 1024


def need(ok, label):
    if not ok:
        raise ValueError(label)


def pin(path, width, digest):
    return {'path': str(path), 'bytes': width, 'sha256': digest}


def raw(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as handle:
        content = handle.read(reference['bytes'] + 1)
    need(len(content) == reference['bytes'] and sha256(content).hexdigest() == reference['sha256'],
         f'CHANGED_EVIDENCE:{path.name}')
    return content


def data(reference):
    return json.loads(raw(reference))


def charge(rows):
    return sum(row['bytes'] + 1 for row in rows)


def same(a, b):
    return (a['path'].casefold() == b['path'].casefold() and
            all(a[key] == b[key] for key in ('identity', 'bytes', 'sha256')))


def main():
    v600 = pin(BASE / 'G2_V600_PARTIAL_ACCEPTANCE_V1.json', 4594,
               'a0e9db9614c7d90735550a7b130377bf1715b9e0e04b8c5773e645689139b01e')
    v587 = pin(BASE / 'G2_V587_NATIVE_PHYSICAL_SOURCE_FLOOR_V1/native_source_floor.actual.json', 8510,
               'f1f1f0c332340fb2ca084f7cb2dae1706eaf9c2575c9346202993f136b0ed8d9')
    build_ref = pin(BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1/build_chain.actual.json', 42858,
                    'efd32f5aee20c4d07d4e5b12e553ad37e0b7ea6456d5795e8e3acc0245aed121')
    obsolete = pin(BASE / 'G2_FORMAL_EXECUTION_PLAN_TEMPLATE_V6.json', 7680,
                   '02e8e7a2c0a03e1c00a17e73664bbacabf37f10a4cc0141107a5313f668b3259')
    observed = data(v600)
    need(observed['state'] == 'ACTUAL_V591_PUBLISHED_AND_COLD_READBACK_BOUND_167_SOURCES' and
         not observed['binding_dispatch_enabled'] and observed['formal_native_starts'] == 0, 'CURRENT_ACCEPTANCE_SCOPE')
    rd = data(observed['independent_ordinary_readback'])
    binding = data(observed['bound_manager_configuration'])
    managed = data(binding['input'])
    control = data(observed['cold_same_sources_control'])
    published = {row['role']: row for row in rd['objects']}
    need(set(published) == {'P', 'S', 'ROOT', 'Entry', 'issuer', 'Observer'} and
         all(same(value, next(row for row in binding['protected_objects'] if row['identity'] == value['identity']))
             for value in published.values()), 'ACTUAL_SIX_OBJECT_JOIN')
    need(all(value['owner'] == 'S-1-5-32-544' and value['ordinary_maximum'] == 1179817 and value['eof']
             for value in published.values()), 'ACTUAL_PUBLISHED_OBJECT_AUTHORITY')
    need(managed['dispatch_enabled'] is False and managed['candidate_attempt_remaining'] == 0 and
         len(managed['runtime_sources']) == 167, 'PREPARATION_NEVER_DISPATCHES')

    old = data(obsolete)
    need(old['approved'] is False and old['Root']['sha256'] != published['ROOT']['sha256'] and
         old['S']['sha256'] != published['S']['sha256'] and old['P']['sha256'] != published['P']['sha256'],
         'HISTORICAL_PLAN_IS_STALE')
    build = data(build_ref)['builds']
    entry = raw(build['Entry']['source']).decode('utf-8')
    issuer = raw(build['issuer']['source']).decode('utf-8')
    gates_start = entry.index('static BOOL entry_gate_fields')
    gates_end = entry.index('uint64_t runs, retries;', gates_start)
    gates = re.findall(r'"([a-zA-Z0-9_]+)"', entry[gates_start:gates_end])
    need(gates == ['full_G4', 'full_B_H', 'all_R1_R8', 'remaining_one_attempt', 'all_owners_priced'] and
         all(f'"{gate}"' in issuer for gate in gates), 'AGREED_NATIVE_CURRENT_GATES')
    declaration = re.search(r'const wchar_t \*names\[\]=\{([^}]+)\};', entry[entry.index('static BOOL entry_plan_shape'):])
    planned_docs = re.findall(r'L"([a-z_]+\.json)"', declaration.group(1))
    need(planned_docs == ['joint_proof.json', 'runtime_certificate.json', 'capacity_certificate.json'], 'ORDERED_FORMAL_PROOFS')
    commit_block = issuer[issuer.index('static BOOL issuer_observe_commit'):issuer.index('static BOOL issuer_observe_start')]
    need(commit_block.index('!issuer_sources_end()') < commit_block.index('BCryptGenRandom') <
         commit_block.index('committed=TRUE') < commit_block.index('COMMIT_OBSERVED'), 'ISSUER_CHALLENGE_SOURCE_ORDER')
    need(issuer.index('"post_commit_challenge"') > issuer.index('static BOOL issuer_observe_start') and
         'strcmp(challenge,post_commit_hex)' in issuer and 'memcmp(approval_pin->identity.id,commit_pin->identity.id,24)' in issuer,
         'POST_COMMIT_SEPARATE_ORIGINAL_AND_CHALLENGE')

    previous = data(v587)
    old_issuer_objects = previous['intersecting_physical_objects'] + previous['issuer_only_physical_objects']
    providers = [row for row in old_issuer_objects if not Path(row['path']).name.lower().startswith('g2_native_')]
    need(len(providers) == 11, 'ISSUER_PROVIDER_SET')
    issuer_now = {row['identity']: row for row in providers + [published[role] for role in ('issuer', 'Entry', 'ROOT', 'S')]}
    manager_now = {row['identity']: row for row in managed['runtime_sources']}
    common = set(issuer_now) & set(manager_now)
    need(len(issuer_now) == 15 and len(manager_now) == 167 and len(common) == 12 and
         all(same(issuer_now[identity], manager_now[identity]) for identity in common), 'ACTUAL_REBASED_PHYSICAL_SOURCE_JOIN')
    merged = manager_now | issuer_now
    named_fixture = control['source_window_work_read_bytes']
    costs = {'actual_manager_runtime_source_objects': len(manager_now), 'current_issuer_primary_hash_objects': len(issuer_now),
             'duplicate_physical_FileIDs': len(common), 'unique_combined_physical_objects': len(merged),
             'manager_body_plus_EOF': charge(manager_now.values()), 'issuer_body_plus_EOF_static': charge(issuer_now.values()),
             'two_owner_without_credit_body_plus_EOF': charge(manager_now.values()) + charge(issuer_now.values()),
             'ideal_only_one_read_per_distinct_object': charge(merged.values()),
             'ideal_single_pass_gap_vs_32MiB': charge(merged.values()) - R32,
             'actual_ordinary_manager_guard_request_observation_with_metadata': named_fixture,
             'conditional_ordinary_guard_observation_plus_issuer_floor': named_fixture + charge(issuer_now.values()),
             'scope': 'only these two routes; no same-attempt reuse credit; full R2, other roles and failure cleanup still open'}
    need(costs['ideal_only_one_read_per_distinct_object'] == 43739275 and
         costs['two_owner_without_credit_body_plus_EOF'] == 56145743 and
         costs['conditional_ordinary_guard_observation_plus_issuer_floor'] == 56678271, 'CURRENT_BINDING_ARITHMETIC')

    draft = {'schema': 'g2-v601-current-physical-input-baseline-not-a-formal-plan/1',
             'document_state': 'VERIFIED_FILE_REFERENCES_ONLY_NO_DISPATCH',
             'source_build': build_ref, 'actual_publication_and_readback': v600,
             'historical_non_compatible_template_remains_archived': obsolete,
             'protected_objects': published, 'actual_owned_source_control': observed['cold_same_sources_control'],
             'native_gate_names': gates, 'ordered_formal_proof_documents': [{
                 'leaf': name, 'actual_path': None, 'physical_FileID': None, 'sha256': None} for name in planned_docs],
             'required_inputs_not_yet_frozen': {'qualified_original_live_issuer': None, 'entry_birth_PID_FileTime': None,
                 'paired_control_directories_FileIDs': None, 'manifest_at_approved_protected_root': None,
                 'independent_live_source_custody_and_initialization': None,
                 'CC01_CC02_joint_B_H_and_all_R1_R8_actual_admission': None},
             'post_approval_order': ['bind a real still-suspended Entry to the independently qualified issuer',
                 'require actual protected qualification plan and matching real Commit',
                 'observe original COMMIT_OBSERVED receipt before taking independent startup decision',
                 'verify separately protected independent approval and its binding to that Commit and distinct process instance'],
             'approval_origin_requires_independent_evidence': True,
             'formal_approved_resources': {f'R{i}': None for i in range(1, 9)},
             'formal_approval_issued': False, 'genuine_Grant_issued': False, 'commit_created': False,
             'startup_approval_precreated': False, 'dispatch_allowed': False,
             'read_floor_after_actual_protection': costs, 'source_read_credit': 0,
             'raw_or_protected_outputs_modified': 0, 'formal_native_starts': 0, 'formal_native_remaining': 1}
    target = HERE / 'current_physical_input_baseline.json'
    with target.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(draft, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': draft['document_state'], 'objects': len(published), 'ordered_proofs': planned_docs,
                      'distinct_body_and_EOF': costs['ideal_only_one_read_per_distinct_object'], 'dispatch_allowed': False}))


if __name__ == '__main__':
    main()
