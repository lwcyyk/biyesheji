"""Bind six physical sources after actual V617 publication and reread."""

from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
import types


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V592=BASE/'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'
V610=BASE/'G2_V610_R8_POST_COMMIT_WINDOW_V1'
V617=BASE/'G2_V617_NATIVE_V610_PROTECTED_PUBLICATION_V1'
ROLES=('S','ROOT','Entry','issuer','Observer')
JOIN_KEYS=('identity','path','bytes','descriptor_sha256','sha256','ordinary_maximum','owner')
CODE=Path(r'D:\G2-CC02-FormalHostCode-V1')


def need(value,label):
    if not value:
        raise ValueError(label)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pinned(path,digest):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==digest,f'V618_REFERENCE_CHANGED:{path.name}')
    return raw


def exact(row):
    path=Path(row['path'])
    raw=pinned(path,row['sha256'])
    need(len(raw)==row['bytes'],'V618_REFERENCE_LENGTH')
    return raw


def as_wire(data):
    return (json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode('utf-8')


def save(path,body):
    with path.open('xb') as output:
        need(output.write(body)==len(body),'V618_STAGE_WRITE')


def module(name,path,raw):
    loaded=types.ModuleType(name)
    loaded.__file__=str(path)
    exec(compile(raw,str(path),'exec'),loaded.__dict__)
    return loaded


def references():
    old_plan=V592/'inputs.bound.v1.json'
    old_raw=pinned(old_plan,'f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f')
    earlier=V592/'bind_published_sources.py'
    earlier_raw=pinned(earlier,'af10e7650284aa5716fd76887b389608f5aa60d77f82a60f41abc0dc47675106')
    v610=V610/'build_chain.actual.json'
    v610_raw=pinned(v610,'871709904c8a7c3aec1b3bd195bcf0d800523e82c4637c0d7e93cc2803bbe113')
    v617=V617/'package.frozen.json'
    pub_raw=pinned(v617,'adacf293fea47c43c3ec03559cc57ef4de82036c85254f18865e66f4a1fae116')
    plan, build, package=map(json.loads,(old_raw,v610_raw,pub_raw))
    entries=json.loads(exact(package['inputs']))['entries']
    need(tuple(row['role'] for row in entries)==ROLES and not plan['dispatch_enabled'] and
         not build['qualified_for_dispatch'] and not package['formal_dispatch_allowed'] and
         all(value is None for value in plan['formal_approved_resources'].values()),'V618_SOURCE_ONLY_SCOPE')
    for row in entries:
        target=Path(row['protected_target'])
        want=build['observer'] if row['role']=='Observer' else build['builds'][row['role']]['binary']
        need(row['frozen_source']==want and target.parent==CODE and target.name==Path(want['path']).name and
             row['desired_disposition']=='CREATE_NEW_ONLY','V618_CURRENT_BUILD_ENTRY')
    return (plan,build,package,entries,module('_v618_v592_helpers',earlier,earlier_raw),
            {'V592_inputs':ref(old_plan,old_raw),'V592_helpers':ref(earlier,earlier_raw),
             'V610_build':ref(v610,v610_raw),'V617_package':ref(v617,pub_raw)})


def apply_binding(plan,package,entries,published,independent,current,p_actual,existing):
    need(len(published)==len(independent)==len(current)==len(entries)==5,'V618_COMPLETE_ROLES')
    g={}
    for entry,original,other,actual in zip(entries,published,independent,current,strict=True):
        expected_role=entry['role']
        need(original['role']==other['role']==expected_role and original['same_original_handle'] is True and
             original['original_closed'] is True,'V618_ORIGINAL_ROLE_OR_CLOSURE')
        fixed=existing.classify_authority(entry,actual)
        for claimed in (original,other):
            need(claimed['eof'] is True and all(claimed[key]==fixed[key] for key in JOIN_KEYS),
                 'V618_INDEPENDENT_OR_CURRENT_FILE_ID_MISMATCH')
        g[expected_role]=fixed
    p_saved=package['reuse_existing_P14']['actual_object']
    p_entry={'role':'P','protected_target':p_saved['path'],
             'frozen_source':package['reuse_existing_P14']['unchanged_candidate']}
    p=existing.classify_authority(p_entry,p_actual)
    need(all(p[key]==p_saved[key]==plan['P_source_guard'][key] for key in JOIN_KEYS),
         'V618_EXISTING_P14_NOT_THE_PUBLISHED_OBJECT')

    old_ids={row['identity'] for row in plan['runtime_sources']}
    old_by_role={row['identity']:row['role'] for row in plan['observer_source_records'] if row['role'] in ROLES}
    new_ids={row['identity'] for row in g.values()}
    need(len(old_ids)==len(plan['runtime_sources'])==167 and len(old_by_role)==5 and
         set(old_by_role)<=old_ids and p['identity'] in old_ids and len(new_ids)==5 and not new_ids&old_ids,
         'V618_NEW_SOURCE_ALIAS_OR_OLD_FILE_ID_REUSE')
    derived=deepcopy(plan)

    def replacement(row):
        role=old_by_role.get(row['identity'])
        if role is None:
            return row.copy()
        current=g[role]
        return {key:current[key] for key in ('path','identity','bytes','sha256')}

    runtime=[replacement(row) for row in plan['runtime_sources']]
    need(len({Path(row['path']) for row in runtime})==len({row['identity'] for row in runtime})==167,
         'V618_RUNTIME_PATH_OR_FILE_ID_COLLISION')
    observer=[g.get(row['role'],row) for row in plan['observer_source_records']]
    need({r['role'] for r in observer}==set(ROLES)|{'SDK','Python'},'V618_OBSERVER_ROLE_SET')
    derived.update(schema='g2-v618-V610-P14-management-bound-source/1',scope='candidate-entry-birth-refusal-v610',
                   runtime_sources=runtime,runtime_source_count=len(runtime),
                   runtime_body_bytes=sum(r['bytes'] for r in runtime),observer_source_records=observer,
                   P_source_guard=p,protected_role_objects=[p,*g.values()],
                   dispatch_enabled=False,candidate_attempt_remaining=0,formal_native_starts=0)
    return derived


def derive_manager(build,plan_ref):
    raw=exact(build['disabled_manager'])
    text=raw.decode('utf-8')
    changes={
        "INPUT_BYTES=57253":f"INPUT_BYTES={plan_ref['bytes']}",
        "INPUT_SHA='f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f'":
            f"INPUT_SHA={plan_ref['sha256']!r}",
        "candidate-entry-birth-refusal-v592":"candidate-entry-birth-refusal-v610",
        'g2_native_source_issuer_v590.exe':'g2_native_source_issuer_v610.exe',
        'g2_native_entry_authority_v590.exe':'g2_native_entry_authority_v610.exe',
    }
    for old,new in changes.items():
        need(text.count(old)==1,'V618_MANAGER_PIN_SITE:'+old)
        text=text.replace(old,new,1)
    gate=text.index("require(plan['dispatch_enabled'] is True and plan['candidate_attempt_remaining']==1,")
    need(gate<text.index('api.create_directory(DIRECTORY,PRIVATE)')<text.index('p,thread,pid=api.create_process'),
         'V618_PREEXISTING_DISPATCH_GATE')
    compile(text,'<v618-bound-manager-definitions>','exec')
    return text.encode('utf-8')


def collect(package,entries,existing):
    pub_ref=package['publisher']
    pub=module('_v618_frozen_v617_readback',Path(pub_ref['path']),exact(pub_ref))
    pub.sys=existing.ReaderArguments(package['wrapper']['sha256'])
    anchors=pub.publisher()
    sdk,api=pub.api_for(anchors)
    output=V617/'publication.actual.json'
    reread_path=V617/'independent_readback.actual.json'
    with ExitStack() as held:
        held.callback(pub.retain_if_unknown,api)
        actor,ordinary=held.enter_context(anchors.ordinary_actor(sdk,api))
        parent_pins=anchors.parents(api,held,ordinary)
        pub_raw=existing.snapshot_read(api,held,output,16384)
        reread_raw=existing.snapshot_read(api,held,reread_path,32768)
        published,independent=json.loads(pub_raw),json.loads(reread_raw)
        terminal=pub.external_exit(anchors,api,held,ordinary)
        sha=sha256(pub_raw).hexdigest()
        need(published['state']=='PASS_PUBLICATION_CURRENT_FIVE_ONLY' and
             published['intents']==published['returned_creates']==len(entries)==5 and
             published['role_starts']==published['formal_native_starts']==0 and
             independent['state']=='PASS_INDEPENDENT_READBACK_CURRENT_FIVE_ONLY' and
             independent['formal_native_starts']==0 and independent['independent_exit']==terminal and
             independent['meter_snapshot_before_final_record']['live_handles']==0 and
             independent['publication_sha256']==terminal['publication_sha256']==sha and
             terminal['publication_path']==str(output) and
             terminal['child_pid']==published['publisher_identity']['pid'] and
             str(terminal['child_created'])==str(published['publisher_identity']['created']),
             'V618_ACTUAL_EXIT_PUBLICATION_AND_READBACK_JOIN')
        stages=[]
        targets=[(Path(row['protected_target']),row['frozen_source']['bytes']) for row in entries]
        p=package['reuse_existing_P14']['actual_object']
        for path,size in [*targets,(Path(p['path']),p['bytes'])]:
            handle=held.enter_context(api.open(path,0x80020080,share=1))
            facts=anchors.target_facts(api,handle,path,ordinary)
            need(facts['bytes']==size,'V618_PHYSICAL_FILE_WIDTH')
            facts.update(sha256=anchors.hash_exact(api,handle,size),eof=True)
            stages.append((handle,facts))
        for handle,initial in stages:
            api.source_end_identity(handle,initial)
        for handle,expected,initial in parent_pins:
            need(anchors.parent_facts(api,expected[0],handle,expected,ordinary)==initial,'V618_ORIGINAL_PARENT_CHANGED')
    need(api.budget.live_handles==0 and not api.budget.retained,'V618_BINDER_HANDLES_UNCONFIRMED')
    return (published['objects'],independent['objects'],[row for _,row in stages[:-1]],stages[-1][1],
            {'observer':actor,'terminal':terminal,'publication':ref(output,pub_raw),
             'independent':ref(reread_path,reread_raw),'meter':api.budget.snapshot()})


def main():
    old,build,package,entries,existing,links=references()
    required=[V617/'publication.actual.json',V617/'independent_readback.actual.json',
              Path(package['protected_exit_witness'])]
    pending=[str(p) for p in required if not p.is_file()]
    if pending:
        print(json.dumps({'state':'WAITING_FOR_V617_ACTUAL_PUBLICATION_AND_READBACK','missing':pending,
                          'actual_bound_plan_created':False,'formal_native_starts':0}))
        return 3
    plan_path=HERE/'inputs.bound.v1.json'
    manager_path=HERE/'management_host.bound.v1.py'
    result_path=HERE/'actual_binding.json'
    need(not any(path.exists() for path in (plan_path,manager_path,result_path)),'V618_BINDER_OUTPUT_EXISTS')
    published,reread,actual,p,joined=collect(package,entries,existing)
    bound=apply_binding(old,package,entries,published,reread,actual,p,existing)
    bound['previous_published_sources']=old['published_sources']
    bound['published_sources']=joined['independent']
    plan_raw=as_wire(bound)
    plan_ref=ref(plan_path,plan_raw)
    manager=derive_manager(build,plan_ref)
    result={'schema':'g2-v618-V610-physical-source-binding/1','state':'ACTUAL_V610_SOURCE_BINDING_ONLY',
            'evidence':links,'runtime_sources':len(bound['runtime_sources']),'new_protected_objects':actual,
            'existing_P14':p,'ordinary_join':joined,'bound_plan':plan_ref,'manager':ref(manager_path,manager),
            'dispatch_enabled':False,'candidate_attempt_remaining':0,'formal_native_starts':0,'formal_native_remaining':1}
    save(plan_path,plan_raw)
    save(manager_path,manager)
    save(result_path,as_wire(result))
    print(json.dumps({'state':result['state'],'objects':result['runtime_sources'],'dispatch_enabled':False}))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
