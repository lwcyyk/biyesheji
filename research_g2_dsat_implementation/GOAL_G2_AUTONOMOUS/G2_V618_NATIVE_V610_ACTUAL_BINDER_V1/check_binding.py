"""Exercise the current binder without writing temporary file identities."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
CODE=HERE/'bind_v610.py'


def check(ok,issue):
    if not ok:
        raise ValueError(issue)


def main():
    raw=CODE.read_bytes()
    scope={'__file__':str(CODE),'__name__':'_v618_closed_binding_component'}
    exec(compile(raw,str(CODE),'exec'),scope)
    old,build,package,entries,existing,links=scope['references']()
    p=deepcopy(package['reuse_existing_P14']['actual_object'])
    current=[{'role':entry['role'],'path':entry['protected_target'],'identity':f'123456789a{index:038x}',
              'bytes':entry['frozen_source']['bytes'],'sha256':entry['frozen_source']['sha256'],
              'owner':'S-1-5-32-544','ordinary_maximum':1179817,'directory':False,
              'descriptor_sha256':existing.CODE_DESCRIPTOR,'eof':True}
             for index,entry in enumerate(entries,1)]
    prior=[{**row,'same_original_handle':True,'original_closed':True} for row in current]
    independent=deepcopy(current)
    apply=scope['apply_binding']
    result=apply(old,package,entries,prior,independent,current,p,existing)
    check(not result['dispatch_enabled'] and result['candidate_attempt_remaining']==0 and
          all(value is None for value in result['formal_approved_resources'].values()),'MODEL_FORMAL_GATE_CHANGED')
    check(result['P_source_guard']['identity']==p['identity'] and result['runtime_source_count']==167 and
          result['runtime_body_bytes']==42819716,'MODEL_SOURCE_COUNTS')
    before_ids={row['identity'] for row in old['runtime_sources']}
    after_ids={row['identity'] for row in result['runtime_sources']}
    check(len(before_ids-after_ids)==len(after_ids-before_ids)==5,'MODEL_FIVE_PHYSICAL_REPLACEMENTS')
    candidate=scope['derive_manager'](build,scope['ref'](HERE/'UNWRITTEN_MODEL_ONLY',scope['as_wire'](result)))
    check(b'g2_native_source_issuer_v610.exe' in candidate and b'g2_native_entry_authority_v610.exe' in candidate
          and b'candidate-entry-birth-refusal-v610' in candidate,'MODEL_MANAGER_NEW_BUILD_BINDING')

    def alter_id(published,reread,again,p14):
        reread[0]['identity']='a'*48

    def alter_descriptor(published,reread,again,p14):
        again[0]['descriptor_sha256']='a'*64

    def unknown_close(published,reread,again,p14):
        published[0]['original_closed']=False

    def alias(published,reread,again,p14):
        for rows in (published,reread,again):
            rows[0]['identity']=rows[1]['identity']

    def adopt_old_identity(published,reread,again,p14):
        for rows in (published,reread,again):
            rows[0]['identity']=old['runtime_sources'][0]['identity']

    def redirect_p(published,reread,again,p14):
        p14['identity']='a'*48

    scenarios=[
        ('same_bytes_different_reread_id',alter_id,'V618_INDEPENDENT_OR_CURRENT_FILE_ID_MISMATCH'),
        ('changed_current_dacl',alter_descriptor,'BINDER_OBJECT_REFERENCE_OR_AUTHORITY'),
        ('publish_original_close_unknown',unknown_close,'V618_ORIGINAL_ROLE_OR_CLOSURE'),
        ('two_roles_share_file_id',alias,'V618_NEW_SOURCE_ALIAS_OR_OLD_FILE_ID_REUSE'),
        ('new_name_with_stale_file_id',adopt_old_identity,'V618_NEW_SOURCE_ALIAS_OR_OLD_FILE_ID_REUSE'),
        ('same_P_bytes_different_id',redirect_p,'V618_EXISTING_P14_NOT_THE_PUBLISHED_OBJECT'),
    ]
    refused={}
    for label,transform,reason in scenarios:
        copied=[deepcopy(value) for value in (prior,independent,current,p)]
        transform(*copied)
        try:
            apply(old,package,entries,*copied,existing)
        except ValueError as error:
            check(str(error)==reason,f'MODEL_REFUSAL_UNEXPECTED:{label}:{error}')
            refused[label]=str(error)
        else:
            raise ValueError(f'MODEL_FALSE_ACCEPT:{label}')
    check(not any((HERE/name).exists() for name in ('actual_binding.json','inputs.bound.v1.json','management_host.bound.v1.py')),
          'MODEL_WROTE_A_PHYSICAL_BINDING')
    actual={'schema':'g2-v618-native-v610-source-binding-model/1','state':'PASS_DISABLED_SOURCE_BINDER_CONTROLS',
            'binder_sha256':sha256(raw).hexdigest(),'source_evidence':links,'memory_only_runtime_objects':167,
            'projected_V610_bytes_on_same_catalogue':result['runtime_body_bytes'],'new_roles':5,
            'actual_file_ids_written':0,'native_starts':0,'negative_controls':refused,
            'actual_bound_plan_created':False,'qualified_for_dispatch':False}
    with (HERE/'binding_controls.actual.json').open('x',encoding='utf-8',newline='\n') as f:
        json.dump(actual,f,indent=2)
        f.write('\n')
    print(json.dumps({'state':actual['state'],'controls':len(refused)+1,'actual_file_ids_written':0}))


if __name__=='__main__':
    main()
