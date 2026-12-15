"""Copy only four frozen data-processing sources, retaining the eight exact predecessors."""
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import threading
import types

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PUBLISHER=BASE/'G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py'
INPUT_SHA='599415c5b2f658b35dbef9506e5b535874be6249cccb1d867fe64bf9cd280296'
INPUT_SIZE=4842
OUTPUT=HERE/'publication.actual.json'
JOURNAL=HERE/'publication.journal.jsonl'
READBACK=HERE/'independent_readback.actual.json'
PREFLIGHT=HERE/'ordinary_preflight.actual.json'
EXIT_RECORD=Path(r'D:\G2-CC02-FormalHostCode-V1\g2_native_publication_v1324.exit.json')
V1081_CURRENT_ROUTE = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1081_NATIVE_V1058_PROTECTED_SOURCE_ROUTE_V1\\protected_source_route.unapproved.json', 'bytes': 11078, 'sha256': '3d31cf8d2c8bc64151847f4ffe9e46343d77445ebafe94623c8f3aa5d5d7df78'}
V1088_READY_READBACK = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1088_NATIVE_V1084_READY_ACTUAL_ACCEPTANCE_V1\\independent_ready_receipt_join.actual.json', 'bytes': 6487, 'sha256': 'c151f03717cb1e57a950e229f0f183314be53e4c9e35c842e716cbc953042f2c'}
PREDECESSOR_ROLES = ('S', 'ROOT', 'Entry', 'issuer', 'Observer', 'PositiveDriver', 'PositiveManager')
CURRENT_ROUTE = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1105_NATIVE_V1101_PUBLISHED_SOURCE_ROUTE_V1\\native_current_V1101_source_route.unapproved.json', 'bytes': 27918, 'sha256': '379adb44cf3688b642c511764d68be78c501f2e1097be97e033f7adb50caffa3'}
PREVIOUS_BINDER = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1103_NATIVE_V1101_BINDER_ONE_FILE_PUBLICATION_V1\\independent_readback.actual.json', 'bytes': 3962, 'sha256': '289cf65b2e01c788d503ffa0cfd4f1dcc531b7d60c51bbc69c64295a0c84db52'}
BOOTSTRAP_RETAINED = []
BOOTSTRAP_IO = {'calls': 0, 'requested': 0}
LEAVES = {'Observer': 'g2_native_live_observer_v1317.py', 'PositiveDriver': 'observer_driver.positive_v1317.py', 'PositiveManager': 'management_host.positive_candidate_v1317.py', 'LateManagerPlan': 'late_bound_manager_plan_v1296.py'}


def need(value,label):
    if not value:raise ValueError(label)

def owned_read(api,path,cap):
    stream=None;closed=False
    if api is not None:api.budget.hold()
    try:
        if api is not None:api.budget.charge('owned_reader_open')
        else:
            need(BOOTSTRAP_IO['calls'] + 3 <= 32
                 and BOOTSTRAP_IO['requested'] + cap + 1 <= 524288,
                 'V1324_BOOTSTRAP_READ_CAP')
            BOOTSTRAP_IO['calls'] += 1
        stream=path.open('rb',buffering=0)
        BOOTSTRAP_RETAINED.append(stream)
        if api is not None:api.budget.charge('owned_reader_read',read=cap+1)
        else:BOOTSTRAP_IO['calls']+=1;BOOTSTRAP_IO['requested']+=cap+1
        raw=stream.read(cap+1)
        need(len(raw)<=cap,'V1324_BOUNDED_READER_WIDTH')
        return raw
    finally:
        if stream is not None:
            try:
                if api is not None:api.budget.charge('owned_reader_close',tail=True)
                else:BOOTSTRAP_IO['calls']+=1
                stream.close();closed=True
            except Exception:
                if api is not None:api.budget.retained.append(stream)
                raise
            else:BOOTSTRAP_RETAINED.remove(stream)
        if api is not None and (stream is None or closed):api.budget.released()

def exact(path,size,digest):
    raw=owned_read(None,path,size)
    need(len(raw)==size and sha256(raw).hexdigest()==digest,'V1324_FROZEN_INPUT')
    return raw

def publisher():
    raw=exact(PUBLISHER,15435,'bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df')
    module=types.ModuleType('_v655_exact_publisher_for_V542')
    module.__file__=str(PUBLISHER);sys.modules[module.__name__]=module
    exec(compile(raw,str(PUBLISHER),'exec'),module.__dict__)
    module.HOST_PID=14520
    module.HOST_BORN=134413599898703617
    return module

def rows(pub):
    record=json.loads(exact(HERE/'inputs.json',INPUT_SIZE,INPUT_SHA))
    need(record['schema']=='g2-v1324-native-checkpoint-four-source-publication/1' and record['formal_native_starts']==0 and
         record['automatic_retries']==0 and record['create_new_per_leaf']==1,'V1324_PLAN_SCOPE')
    for support in record['component_acceptance'].values():
        acceptance=json.loads(exact(Path(support['path']),support['bytes'],support['sha256']))
        need(acceptance['formal_native_starts']==0 and acceptance['formal_native_remaining']==1 and
             acceptance['formal_dispatch_allowed'] is False,'V1324_COMPONENT_SCOPE')
    values=record['entries']
    need([row['role'] for row in values]==list(LEAVES) and
         sum(row['frozen_source']['bytes'] for row in values)==record['body_bytes'],'V1324_INPUT_SET')
    for row in values:
        need(Path(row['protected_target'])==pub.CODE/LEAVES[row['role']] and
             row['desired_disposition']=='CREATE_NEW_ONLY','V1324_TARGET_SCOPE')
    need(len(values)==4 and record['body_bytes']==196097 and
         record['formal_dispatch_allowed'] is False and record['formal_native_remaining']==1 and
         record['formal_R56_starts']==record['formal_R47_starts']==0 and
         len({row['frozen_source']['identity'] for row in values})==4,'V1324_EXCLUSIVE_SET')
    return values

def require_source_ids(entries,sources):
    need(len(sources)==len(LEAVES) and all(
         source[1]['identity']==row['frozen_source']['identity']
         for row,source in zip(entries,sources,strict=True)),'V1324_FROZEN_SOURCE_FILE_ID')

def api_for(pub):
    raw=exact(pub.SDK,187148,'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
    sdk=types.ModuleType('_v575_exact_sdk');sdk.__file__=str(pub.SDK);sys.modules[sdk.__name__]=sdk
    exec(compile(raw,str(pub.SDK),'exec'),sdk.__dict__)
    limits=sdk.default_limits()
    limits['R2'].update(work_calls=1024,tail_calls=256,work_read_bytes=5*1024*1024,tail_read_bytes=512*1024)
    limits['R1']['process_starts'] = 0
    limits['R3']['handles']=32
    limits['R4'].update(files=len(LEAVES)+2 if sys.argv[1]=='--publish' else 1,directories=0)
    limits['R6']['write_bytes']=2*1024*1024
    limits['R7']['retained_bytes']=2*1024*1024
    return sdk,sdk.Win32(sdk.new_budget(limits))

def raw_record(api,path,body):
    need(len(body)<=16384,'V1324_FINAL_RECORD_WIDTH')
    api.budget.creation('files')
    api.budget.charge('record_open_write_flush_close_reserved',calls=4,write=len(body),tail=True)
    api.budget.hold();stream=None;closed=False
    try:
        stream=path.open('xb',buffering=0)
        need(stream.write(body)==len(body),'V1324_RECORD_SHORT_WRITE')
        os.fsync(stream.fileno())
    finally:
        if stream is not None:
            try:stream.close();closed=True
            except Exception:
                api.budget.retained.append(stream)
                raise
        if stream is None or closed:api.budget.released()

def record(api,path,value):
    raw=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    raw_record(api,path,raw)

def retain_if_unknown(api):
    if BOOTSTRAP_RETAINED or (api is not None and (api.budget.retained or api.budget.live_handles)):
        try:
            print(json.dumps({'state':'UNKNOWN_CUSTODY_NO_RETRY','retained_handles':api.budget.live_handles if api is not None else len(BOOTSTRAP_RETAINED),
                              'formal_native_starts':0}),flush=True)
        except Exception:pass
        finally:threading.Event().wait()

def exists(api,path):
    api.budget.charge('Path_exists_explicit_preflight')
    return path.exists()

def pinned_document(api, reference):
    raw = owned_read(api, Path(reference['path']), reference['bytes'])
    need(len(raw) == reference['bytes'] and sha256(raw).hexdigest() == reference['sha256'],
         'V1324_PREDECESSOR_RECEIPT_DIGEST')
    return json.loads(raw)


def hold_predecessors(pub, api, stack, ordinary, target):
    route = pinned_document(api, V1081_CURRENT_ROUTE)
    ready = pinned_document(api, V1088_READY_READBACK)
    selected = route['selected_role_originals']
    need(route['state'] == 'SEVEN_CURRENT_PHYSICAL_ORIGINALS_JOINED_TO_UNAPPROVED_RUNTIME_BASE'
         and route['formal_dispatch_allowed'] is False and route['formal_native_starts'] == 0
         and ready['state'] == 'V1084_ACTUAL_READY_SEVEN_ORIGINALS_AND_REFUSAL_VERIFIED'
         and ready['formal_native_starts'] == 0 and ready['formal_dispatch_allowed'] is False
         and set(selected) == set(PREDECESSOR_ROLES),
         'V1324_CURRENT_PHYSICAL_READBACK_REQUIRED')
    records = [selected[role] for role in PREDECESSOR_ROLES]
    need(ready['current_seven_file_ids'] == {role: row['identity'] for role, row in selected.items()}
         and len({row['identity'] for row in records}) == len(PREDECESSOR_ROLES)
         and all(row['role'] == role and row['eof'] is True for role, row in zip(PREDECESSOR_ROLES, records, strict=True)),
         'V1324_EXACT_CURRENT_PREDECESSOR_SET')
    newest=pinned_document(api,CURRENT_ROUTE)
    binder=pinned_document(api,PREVIOUS_BINDER)
    pinned=newest['current_eight_role_records']
    need(newest['state']=='PROTECTED_V1101_ONLY_SWITCHED_IN_UNAPPROVED_SOURCE_ROUTE' and
         newest['formal_dispatch_allowed'] is False and newest['formal_native_starts']==0 and
         newest['formal_native_remaining']==1 and newest['binder_release']['independent_readback']==PREVIOUS_BINDER and
         binder['state']=='PASS_INDEPENDENT_READBACK_NATIVE_V1101_TERMINAL_BINDER_ONLY' and
         binder['formal_native_starts']==0 and binder['independent_exit']['native_exit']==0 and
         set(pinned)==set(PREDECESSOR_ROLES)|{'LateManagerPlan'} and
         binder['predecessor_originals']==ready['current_seven_file_ids'],'V1324_EIGHT_PREDECESSORS_REQUIRED')
    keys=('path','role','identity','bytes','sha256','descriptor_sha256','owner','ordinary_maximum','eof')
    need(all(all(pinned[k][field]==selected[k][field] for field in keys) for k in PREDECESSOR_ROLES)
         and len(binder['objects'])==1 and all(
         pinned['LateManagerPlan'][field]==binder['objects'][0][field] for field in keys),'V1324_EXACT_PREDECESSOR_JOIN')
    records.append(pinned['LateManagerPlan'])
    need(len({r['identity'] for r in records})==8 and
         not {Path(x['path']) for x in records}.intersection(pub.CODE/n for n in LEAVES.values()),
         'V1324_SOURCE_OR_DESTINATION_ALIAS')
    held = []
    for expected in records:
        path = Path(expected['path'])
        need(path.parent == pub.CODE and path != target, 'V1324_PREDECESSOR_PATH_SCOPE')
        handle = stack.enter_context(api.open(path, 0x80020080, share=1))
        current = pub.target_facts(api, handle, path, ordinary)
        fields = ('path', 'identity', 'bytes', 'descriptor_sha256', 'owner',
                  'ordinary_maximum', 'directory')
        need(all(current[name] == expected[name] for name in fields),
             'V1324_PREDECESSOR_ORIGINAL_IDENTITY')
        need(pub.hash_exact(api, handle, expected['bytes']) == expected['sha256'],
             'V1324_PREDECESSOR_EXACT_BYTES_AND_EOF')
        api.source_end_identity(handle, current)
        held.append((expected['role'], handle, current))
    return held


def recheck_predecessors(pub, api, held, ordinary):
    for _, handle, before in held:
        api.source_end_identity(handle, before)
        need(pub.target_facts(api, handle, Path(before['path']), ordinary) == before,
             'V1324_PREDECESSOR_CHANGED_WHILE_HELD')


def predecessor_summary(held):
    return {role: current['identity'] for role, _, current in held}


def emit(api,value):
    text=json.dumps(value,ensure_ascii=True)
    need(len(text)+1<=16384,'V1324_STDOUT_WIDTH')
    api.budget.charge('diagnostic_print_flush',calls=2,write=len(text)+1,tail=True)
    print(text,flush=True)

def external_exit(pub,api,stack,ordinary):
    handle=stack.enter_context(api.open(EXIT_RECORD,0x80020080,share=1))
    facts=api.identity(handle,EXIT_RECORD)
    descriptor=api.descriptor(handle)
    allowed=api.allowed_mask(descriptor['raw'],ordinary)
    need(descriptor['owner']=='S-1-5-32-544' and descriptor['protected'] and
         descriptor['sha256']=='d2b1b68c9dd6b48e96c97e894e4dc2f4e2bbc0bf19bbbbc6d857c41e5d03a5d8' and
         allowed==1179817 and not allowed&0xD0156,'V1324_EXACT_DOTNET_WITNESS_AUTHORITY')
    need(0<facts['bytes']<=8192,'V1324_PROTECTED_EXIT_WIDTH')
    raw=api.read(handle,facts['bytes'])
    need(len(raw)==facts['bytes'] and not api.read(handle,1),'V1324_PROTECTED_EXIT_EOF')
    api.source_end_identity(handle,facts)
    value=json.loads(raw)
    source=owned_read(api,Path(__file__),32768)
    wrapper=owned_read(api,HERE/'publish_from_existing_console.ps1',32768)
    need(sha256(wrapper).hexdigest()==sys.argv[2],'V1324_READER_WRAPPER_PIN')
    need(value['schema']=='g2-v1324-protected-original-exit/1' and value['native_exit']==0 and
         value['parent_pid']==14520 and str(value['parent_created'])=='134413599898703617' and
         value['publisher_source_sha256']==sha256(source).hexdigest() and value['input_sha256']==INPUT_SHA and
         value['wrapper_source_sha256']==sys.argv[2] and int(value['child_pid'])>0 and
         int(value['child_exited'])>=int(value['child_created'])>0 and
         value['original_terminal'] is True and value['original_close_returned'] is True and
         value['stdout_eof'] and value['stderr_eof'] and not value['child_job'] and
         value['child_image']==str(pub.PYTHON),'V1324_TRUSTED_ORIGINAL_EXIT_REQUIRED')
    for lane,cap in (('stdout',16384),('stderr',8192)):
        path=HERE/('publisher.'+lane+'.raw')
        need(value[lane+'_path']==str(path),'V1324_OUTER_RAW_PATH')
        body=owned_read(api,path,cap)
        need(len(body)==value[lane+'_bytes'] and sha256(body).hexdigest()==value[lane+'_sha256'],
             'V1324_OUTER_RAW_CONTENT_BINDING')
    return value

def ordinary_preflight(pub,sdk,api,entries):
    need(not exists(api,PREFLIGHT),'V1324_PREFLIGHT_ALREADY_RECORDED')
    result={'schema':'g2-v1324-native-checkpoint-ordinary-preflight/1','state':'UNKNOWN',
            'formal_native_starts':0,'protected_writes':0,'role_starts':0}
    try:
        with pub.ordinary_actor(sdk,api) as (actor,token),ExitStack() as stack:
            result['actor']=actor
            parents=pub.parents(api,stack,token)
            predecessors = hold_predecessors(pub, api, stack, token, Path(entries[0]['protected_target']))
            result['predecessor_originals'] = predecessor_summary(predecessors)
            pub.strict_absence(api,EXIT_RECORD)
            for row in entries:pub.strict_absence(api,Path(row['protected_target']))
            sources=[pub.pin_source(api,stack,row['frozen_source']) for row in entries]
            need(len({row[1]['identity'] for row in sources})==len(LEAVES),'V1324_SOURCE_ALIAS')
            require_source_ids(entries,sources)
            result['source_objects']=[{'role':row['role'],**source[1],
                                       'sha256':row['frozen_source']['sha256']}
                                      for row,source in zip(entries,sources,strict=True)]
            result['parents']=[row[2] for row in parents]
            for handle,before in sources:api.source_end_identity(handle,before)
            recheck_predecessors(pub, api, predecessors, token)
        result['state']='PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY'
    except Exception as error:
        result['issue']={'type':type(error).__name__,'message':str(error)[:256]}
    retain_if_unknown(api)
    result['bootstrap_io'] = dict(BOOTSTRAP_IO)
    result['meter_snapshot_before_final_record']=api.budget.snapshot()
    result['final_record_suffix']={'file_creations':1,'selected_operations':4,'write_bytes':'actual final file length','stdout_selected_operations':2}
    record(api,PREFLIGHT,result)
    emit(api,{'state':result['state'],'path':str(PREFLIGHT)})
    return 0 if result['state'].startswith('PASS_') else 2

def publish(pub,sdk,api,entries):
    need(not any(exists(api,path) for path in (JOURNAL,OUTPUT,READBACK)),'V1324_ALREADY_ATTEMPTED')
    result={'schema':'g2-v1324-native-checkpoint-four-source-publication/1','state':'UNKNOWN_NO_RETRY',
            'formal_native_starts':0,'role_starts':0,'automatic_retries':0,
            'intents':0,'returned_creates':0,'objects':[]}
    journal=None;copy_facts_complete=False
    try:
        with ExitStack() as stack:
            console,result['original_console']=pub.attached_console(sdk,api,stack)
            result['publisher_identity']=api.fingerprint(types.SimpleNamespace(value=api.GetCurrentProcess()),expected_pid=os.getpid())
            ordinary=stack.enter_context(api.linked_ordinary_token())
            parents=pub.parents(api,stack,ordinary)
            predecessors = hold_predecessors(pub, api, stack, ordinary, Path(entries[0]['protected_target']))
            result['predecessor_originals'] = predecessor_summary(predecessors)
            pub.strict_absence(api,EXIT_RECORD)
            for row in entries:pub.strict_absence(api,Path(row['protected_target']))
            sources=[pub.pin_source(api,stack,row['frozen_source']) for row in entries]
            need(len({row[1]['identity'] for row in sources})==len(LEAVES),'V1324_SOURCE_ALIAS')
            require_source_ids(entries,sources)
            api.budget.creation('files');api.budget.charge('journal_create')
            journal=JOURNAL.open('xb',buffering=0);api.budget.hold()
            pub.journal_event(api,journal,'BEGIN_WITH_PINNED_SOURCES',[source[1] for source in sources])
            pub.journal_event(api, journal, 'PREDECESSORS_HELD', result['predecessor_originals'])
            result['parents']=[row[2] for row in parents]
            descriptor='O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FRFX;;;'+sdk.OWNER_SID+')'
            def event(stage,value):
                pub.journal_event(api,journal,stage,value)
                if stage=='CREATE_NEW_INTENT':result['intents']+=1
                if stage=='CREATE_NEW_RETURNED':result['returned_creates']+=1
            for row,(source,original) in zip(entries,sources,strict=True):
                target=Path(row['protected_target'])
                observed=pub.change_one(api,source,original,row['frozen_source'],target,descriptor,
                    lambda handle:pub.target_facts(api,handle,target,ordinary),event)
                result['objects'].append({'role':row['role'],**observed})
            need(len({r['identity'] for r in result['objects']}|set(result['predecessor_originals'].values())|
                      {r['frozen_source']['identity'] for r in entries})==16,'V1324_FRESH_FILE_IDS')
            for handle,expected,before in parents:
                need(pub.parent_facts(api,expected[0],handle,expected,ordinary)==before,'V1324_PARENT_CHANGED')
            for handle,before in sources:api.source_end_identity(handle,before)
            recheck_predecessors(pub, api, predecessors, ordinary)
            pub.journal_event(api, journal, 'PREDECESSOR_END_IDENTITY_CONFIRMED', result['predecessor_originals'])
            need(not api.wait(console,0) and api.fingerprint(console,expected_pid=pub.HOST_PID)==result['original_console'],
                 'V1324_ORIGINAL_CONSOLE_END')
            pub.journal_event(api,journal,'ALL_TARGETS_OBSERVED',len(result['objects']))
        copy_facts_complete=True
    except Exception as error:
        result['issue']={'type':type(error).__name__,'message':str(error)[:512],'winerror':getattr(error,'winerror',None)}
        if journal is not None:
            try:pub.journal_event(api,journal,'FIRST_FAILURE_RETAIN',result['issue'],tail=True)
            except Exception as secondary:result['journal_issue']=type(secondary).__name__
    finally:
        if journal is not None:
            try:
                api.budget.charge('journal_close',tail=True)
                journal.close();api.budget.released()
            except Exception as error:
                api.budget.retained.append(journal);result['journal_close_issue']=type(error).__name__
                result['state']='UNKNOWN_CUSTODY_NO_RETRY'
    if copy_facts_complete and not api.budget.retained and api.budget.live_handles==0:
        result['state']='PASS_PUBLICATION_NATIVE_V1317_CHECKPOINT_FOUR_SOURCES_ONLY'
    elif api.budget.retained or api.budget.live_handles:
        result['state']='UNKNOWN_CUSTODY_NO_RETRY'
    result['receipt_scope']='facts before own final-record flush/close; require bound independent native exit0'
    result['bootstrap_io'] = dict(BOOTSTRAP_IO)
    result['meter_snapshot_before_final_record']=api.budget.snapshot()
    result['final_record_suffix']={'file_creations':1,'selected_operations':4,'write_bytes':'actual final file length','stdout_selected_operations':2}
    # A qualified preflight refusal creates no attempt slot or final record.
    if journal is not None:record(api,OUTPUT,result)
    emit(api,result)
    retain_if_unknown(api)
    return 0 if result['state']=='PASS_PUBLICATION_NATIVE_V1317_CHECKPOINT_FOUR_SOURCES_ONLY' else 2

def independent_readback(pub,sdk,api,entries):
    need(not exists(api,READBACK),'V1324_READBACK_ALREADY_RECORDED')
    raw=owned_read(api,OUTPUT,16384)
    need(len(raw)<=16384,'V1324_PUBLICATION_RECORD_WIDTH')
    before=json.loads(raw)
    need(before['state']=='PASS_PUBLICATION_NATIVE_V1317_CHECKPOINT_FOUR_SOURCES_ONLY' and before['intents']==len(LEAVES) and
         before['returned_creates']==len(LEAVES) and len(before['objects'])==len(LEAVES) and before['formal_native_starts']==0,
         'V1324_PUBLICATION_NOT_COMPLETE')
    result={'schema':'g2-v1324-native-checkpoint-four-source-independent-readback/1','state':'UNKNOWN_NO_RETRY',
            'publication_sha256':sha256(raw).hexdigest(),'objects':[],'formal_native_starts':0}
    with pub.ordinary_actor(sdk,api) as (actor,ordinary),ExitStack() as stack:
        result['actor']=actor;parents=pub.parents(api,stack,ordinary)
        predecessors = hold_predecessors(pub, api, stack, ordinary, Path(entries[0]['protected_target']))
        result['predecessor_originals'] = predecessor_summary(predecessors)
        need(before['predecessor_originals'] == result['predecessor_originals'], 'V1324_READBACK_PREDECESSOR_JOIN')
        independent_exit=external_exit(pub,api,stack,ordinary)
        need(independent_exit['publication_path']==str(OUTPUT) and independent_exit['publication_sha256']==sha256(raw).hexdigest() and
             independent_exit['child_pid']==before['publisher_identity']['pid'] and
             str(independent_exit['child_created'])==str(before['publisher_identity']['created']),'V1324_ORIGINAL_PUBLICATION_JOIN')
        result['independent_exit']=independent_exit
        for row,prior in zip(entries,before['objects'],strict=True):
            path=Path(row['protected_target']);source=row['frozen_source']
            handle=stack.enter_context(api.open(path,0x80020080,share=1))
            actual=pub.target_facts(api,handle,path,ordinary)
            need(prior['role']==row['role'] and actual['identity']==prior['identity'] and
                 actual['bytes']==source['bytes'] and actual['descriptor_sha256']==prior['descriptor_sha256'] and
                 pub.hash_exact(api,handle,source['bytes'])==source['sha256']==prior['sha256'],
                 'V1324_ACTUAL_INDEPENDENT_READBACK')
            api.source_end_identity(handle,actual)
            result['objects'].append({'role':row['role'],**actual,'sha256':source['sha256'],'eof':True})
        need(len({r['identity'] for r in result['objects']}|set(result['predecessor_originals'].values())|
                 {r['frozen_source']['identity'] for r in entries})==16,'V1324_FRESH_FILE_IDS')
        for handle,expected,prior in parents:
            need(pub.parent_facts(api,expected[0],handle,expected,ordinary)==prior,'V1324_READBACK_PARENT_CHANGED')
        recheck_predecessors(pub, api, predecessors, ordinary)
    retain_if_unknown(api)
    result['state']='PASS_INDEPENDENT_READBACK_NATIVE_V1317_CHECKPOINT_FOUR_SOURCES_ONLY'
    result['bootstrap_io'] = dict(BOOTSTRAP_IO)
    result['meter_snapshot_before_final_record']=api.budget.snapshot()
    result['final_record_suffix']={'file_creations':1,'selected_operations':4,'write_bytes':'actual final file length','stdout_selected_operations':2}
    record(api,READBACK,result)
    emit(api,{'state':result['state'],'objects':len(LEAVES)})
    return 0

def main():
    api=None
    try:
        need(sys.argv[1:] in (['--publish'],['--ordinary-preflight']) or
             (len(sys.argv)==3 and sys.argv[1]=='--independent-readback' and len(sys.argv[2])==64 and
              all(c in '0123456789abcdef' for c in sys.argv[2])),'V1324_MODE')
        pub=publisher()
        need(Path(sys.executable)==pub.PYTHON and sys.flags.isolated and sys.flags.no_site and
             sys.dont_write_bytecode and sys.flags.utf8_mode,'V1324_PYTHON_FLAGS')
        exact(pub.PYTHON,106328,'467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec')
        sdk,api=api_for(pub);entries=rows(pub)
        if sys.argv[1]=='--ordinary-preflight':return ordinary_preflight(pub,sdk,api,entries)
        if sys.argv[1]=='--publish':return publish(pub,sdk,api,entries)
        return independent_readback(pub,sdk,api,entries)
    except Exception as error:
        try:
            value={'state':'UNKNOWN_NO_RETRY','issue':{'type':type(error).__name__,'message':str(error)[:192]},'formal_native_starts':0}
            if api is not None:emit(api,value)
            else:print(json.dumps(value,ensure_ascii=True),flush=True)
        except Exception:pass
        return 2
    finally:
        retain_if_unknown(api)

if __name__=='__main__':raise SystemExit(main())
