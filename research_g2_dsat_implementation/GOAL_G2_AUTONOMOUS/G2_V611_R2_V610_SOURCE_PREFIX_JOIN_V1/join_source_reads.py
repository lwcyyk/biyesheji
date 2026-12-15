"""Join the unconditional source reads of the successful candidate prefix."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V592 = BASE/'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'
V610 = BASE/'G2_V610_R8_POST_COMMIT_WINDOW_V1'
ROLES = ('issuer', 'Entry', 'ROOT', 'S', 'Observer')


def need(ok, label):
    if not ok:
        raise ValueError(label)


def ref(path, raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def read(row):
    path = Path(row['path'])
    raw = path.read_bytes()
    need(ref(path,raw)==row, f'FILE_CHANGED:{path.name}')
    return raw


def load(path, expected):
    raw = path.read_bytes()
    row = ref(path,raw)
    need(row['sha256']==expected, f'BOUND_SOURCE_CHANGED:{path.name}')
    return json.loads(raw),row


def read_ledger(rows, quantum):
    return {'objects':len(rows),'body_plus_eof_request_bytes':sum(r['bytes']+1 for r in rows),
            'body_and_eof_read_requests':sum((r['bytes']+quantum-1)//quantum+1 for r in rows),
            'chunk_bytes':quantum}


def main():
    build, build_ref=load(V610/'build_chain.actual.json',
                         '871709904c8a7c3aec1b3bd195bcf0d800523e82c4637c0d7e93cc2803bbe113')
    inputs, inputs_ref=load(V592/'inputs.bound.v1.json',
                           'f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f')
    accepted, accept_ref=load(BASE/'G2_V600_PARTIAL_ACCEPTANCE_V1.json',
                             'a0e9db9614c7d90735550a7b130377bf1715b9e0e04b8c5773e645689139b01e')
    prior, prior_ref=load(BASE/'G2_V601_NATIVE_FORMAL_INPUT_BASELINE_V1'/'current_physical_input_baseline.json',
                         'c99205e05926e4d50b7b8f9dce30aaa552c51ffb8c59e069d1611e85f2fdfcf8')
    provider_evidence, provider_ref=load(BASE/'G2_V587_NATIVE_PHYSICAL_SOURCE_FLOOR_V1'/'native_source_floor.actual.json',
                                        'f1f1f0c332340fb2ca084f7cb2dae1706eaf9c2575c9346202993f136b0ed8d9')
    need(not inputs['dispatch_enabled'] and not build['qualified_for_dispatch'] and
         build['formal_native_starts']==build['protected_publications']==0,'UNPUBLISHED_COMPOSITION')
    published=json.loads(read(accepted['independent_ordinary_readback']))
    old={r['role']:r for r in published['objects']}
    records={r['role']:r for r in inputs['observer_source_records']}
    need(set(records)==set(ROLES)|{'SDK','Python'},'OBSERVED_SOURCE_RECORDS')
    for role in ROLES:
        need(all(old[role][k]==records[role][k] for k in ('bytes','sha256','identity','path')),
             f'ACTUAL_V590_READBACK_BINDING:{role}')
    disabled_manager=read(build['disabled_manager'])
    observer_code=read(build['observer'])
    driver=read(inputs['driver'])
    issuer_bytes=read(build['builds']['issuer']['source'])
    issuer_root=Path(build['builds']['issuer']['source']['path']).parent
    source_prep=issuer_root/'source_preparation.c'
    issuer_core=issuer_root/'supervisor_candidate.c'
    staged={Path(r['candidate']['path']):r['candidate'] for r in build['isolated_sources']}
    prep=read(staged[source_prep])
    core=read(staged[issuer_core])
    need(all(needle in disabled_manager for needle in (
         b'for source in plan[\'runtime_sources\']',b'count=min(left,65536)',b'not api.read(handle,1)',
         b'sdk_raw=exact(SDK,187148',b"driver=exact(Path(plan['driver']['path'])",
         b'obs_raw=exact(Path(obs_ref[\'path\'])')) and
         all(needle in observer_code for needle in (b'for row in self.sources.values():',b'chunk=min(65536,remaining)',
         b'not self.api.read(handle,1)')) and
         all(needle in driver for needle in (b'raw=source.read(record[\'bytes\']+1)',
         b"exact_module('_v577_exact_sdk'",b"exact_module('_v577_exact_observer'")),'PYTHON_BODY_AND_EOF_SITES')
    need(b'issuer_record_sources(self_sha)' in issuer_bytes and b'issuer_pin_role(&prep.self' in prep and
         b'g2_source_lease_acquire(pin,g2_formal_providers[i].path' in prep and
         b'#define HASH_CHUNK 131072' in core and b'ReadFile(h,C.hash_buffer,1,&got,NULL)' in core,
         'NATIVE_BODY_AND_EOF_SITES')

    by_role={role:build['builds'][role]['binary'] for role in ROLES if role!='Observer'}
    by_role['Observer']=build['observer']
    manager=inputs['runtime_sources']
    need(len(manager)==len({r['identity'] for r in manager})==167,'V592_167_PHYSICAL_ROWS')
    replacement_by_id={old[r]['identity']:r for r in ROLES}
    swaps=[]
    for role,row in by_role.items():
        read(row)
        switches={'role':role,'old_guarded':{k:old[role][k] for k in ('path','bytes','sha256','identity')},
                  'new_candidate':row,'new_protected_identity':None,
                  'body_bytes_difference':row['bytes']-old[role]['bytes']}
        swaps.append(switches)

    def rebase(row):
        role=replacement_by_id.get(row['identity'])
        if role is None:
            return row
        need(all(row[k]==old[role][k] for k in ('bytes','sha256','identity')), 'V590_ROLE_PIN_CHANGED')
        return by_role[role]

    providers=[r for r in provider_evidence['intersecting_physical_objects'] +
               provider_evidence['issuer_only_physical_objects'] if not Path(r['path']).name.startswith('g2_native_')]
    need(len(providers)==11 and set(replacement_by_id)<= {r['identity'] for r in manager},'CURRENT_ROLE_COMPOSITION')
    prior_ledger=prior['read_floor_after_actual_protection']
    raw_manager=read_ledger(manager,65536)
    raw_issuer=read_ledger(providers+[old[r] for r in ROLES if r!='Observer'],131072)
    need(raw_manager['body_plus_eof_request_bytes']==prior_ledger['manager_body_plus_EOF'] and
         raw_issuer['body_plus_eof_request_bytes']==prior_ledger['issuer_body_plus_EOF_static'],
         'V601_REFERENCE_RECONCILIATION')
    manager_cost=read_ledger([rebase(row) for row in manager],65536)
    observe_cost=read_ledger([by_role.get(r,records[r]) for r in records],65536)
    issuer_cost=read_ledger(providers+[by_role[r] for r in ROLES if r!='Observer'],131072)
    old_keys={r['identity'] for r in manager}
    joint_unique=read_ledger([rebase(r) for r in manager]+[r for r in providers if r['identity'] not in old_keys],65536)
    need(joint_unique['objects']==170,'ONLY_IDEAL_PHYSICAL_MERGE')
    lanes={'guarded_hash':{'manager':manager_cost,'observer':observe_cost,'issuer':issuer_cost}}
    loader_rows=[
        {'owner':'manager','ordinary_loader_site':'manager SDK', 'bytes':records['SDK']['bytes']+1},
        {'owner':'manager','ordinary_loader_site':'observer adapter for capture', 'bytes':by_role['Observer']['bytes']+1},
        {'owner':'manager','ordinary_loader_site':'observer driver', 'bytes':inputs['driver']['bytes']+1},
        {'owner':'observer','ordinary_loader_site':'observer SDK', 'bytes':records['SDK']['bytes']+1},
        {'owner':'observer','ordinary_loader_site':'observer adapter', 'bytes':by_role['Observer']['bytes']+1},
    ]
    guarded_total=sum(r['body_plus_eof_request_bytes'] for r in lanes['guarded_hash'].values())
    separate_loader_total=sum(r['bytes'] for r in loader_rows)
    floor=guarded_total+separate_loader_total
    ideal=joint_unique['body_plus_eof_request_bytes']
    need((guarded_total,separate_loader_total,floor,ideal)==(57583452,443522,58026974,43755462),
         'CURRENT_RESOURCE_ARITHMETIC')
    ref32=32*1024*1024
    ref64=64*1024*1024
    result={'schema':'g2-v611-source-prefix-R2-join/1','state':'CURRENT_CANDIDATE_SOURCE_PREFIX_LOWER_BOUND',
            'sources':{'V610':build_ref,'V592':inputs_ref,'V600':accept_ref,'V601':prior_ref,'V587':provider_ref,
                       'V610_issuer_source_preparer':staged[source_prep],'V610_issuer_R2_reader':staged[issuer_core]},
            'scope':ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),'five_unpublished_substitutions':swaps,
            'guarded_hash_lanes':lanes['guarded_hash'],'guarded_source_lower_bytes':guarded_total,
            'additional_existing_bootstrap_route':loader_rows,'bootstrap_read_request_bytes':separate_loader_total,
            'conditional_three_owner_named_prefix_bytes':floor,
            'only_ideal_one_read_per_distinct_source_bytes':ideal,
            'conditional_difference_above_32MiB':floor-ref32,'ideal_difference_above_32MiB':ideal-ref32,
            'unassigned_bytes_to_64MiB_reference_before_other_costs':ref64-floor,
            'comparison_scope':{'32_MiB':'existing inner P owner-sum cap; only compare broad prefix arithmetically',
                                '64_MiB':'V592 management work-read preparation precedent; no formal credit'},
            'separately_conditional_V610_postcommit_receive_maximum':build['native_fixture'],
            'not_in_lower_bound':['other code loading','metadata read requests','remaining Entry/ROOT/S/P reads',
                                  'control documents','raw readback and failure cleanup'],
            'full_joint_R2_worst_case':None,'formal_R2_approved':None,'qualified_for_dispatch':False,
            'protected_object_reads_in_this_audit':0,'formal_native_starts':0,'formal_native_remaining':1}
    path=HERE/'R2_source_prefix.actual.json'
    with path.open('x',encoding='utf-8',newline='\n') as out:
        json.dump(result,out,indent=2,ensure_ascii=False)
        out.write('\n')
    print(json.dumps({'conditional_prefix_bytes':floor,'ideal_distinct_bytes':ideal,
                      'references_gap32':floor-ref32,'reference_remainder64':ref64-floor}))


if __name__=='__main__':
    main()
