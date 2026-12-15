"""Publish only the fixed R1266 Driver and supervisor as new files for independent readback."""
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
INPUT_SHA='6788cfa3297b55783507b345e407f0c78bf9802992620f8341ce4ebdfc85efa9'
INPUT_SIZE=3299
OUTPUT=HERE/'publication.actual.json'
JOURNAL=HERE/'publication.journal.jsonl'
READBACK=HERE/'independent_readback.actual.json'
PREFLIGHT=HERE/'ordinary_preflight.actual.json'
EXIT_RECORD=Path(r'D:\G2-CC02-FormalHostCode-V1\g2_r47_publication_v1274.exit.json')
PRIOR_READBACK_REF={'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V847_R47_REFUSAL_ARCHIVE_PAIR_PUBLICATION_V1\\independent_readback.actual.json', 'bytes': 3943, 'sha256': 'c6f05d3b2786d47a893fa61b0fe7529198d11b4adfec713b351fc53bf1036d1c'}
SOURCE_PREFLIGHT_REF={'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V997_R47_R997_FAILURE_FRAME_LIVE_CUTOFF_CONTROL_V1\\formal_draft_rebinding.actual.json', 'bytes': 1814, 'sha256': 'c131c211d1712eca63a53a29602a2215b3cc746352d7d5fc4f759cb9b553428c'}
BOOTSTRAP_RETAINED=[]
BOOTSTRAP_IO={'calls':0,'requested':0}
LEAVES={'R47Driver': 'G2_R47_PY312_SOURCE_ONLY_V1/r47_code/test_dsat_runner_poison_classification_r1266.py', 'R47Supervisor': 'G2_R47_PY312_SOURCE_ONLY_V1/r47_code/run_dsat_poison28_supervisor_r1266.py'}


def need(value,label):
    if not value:raise ValueError(label)

def owned_read(api,path,cap):
    stream=None;closed=False
    if api is not None:api.budget.hold()
    try:
        if api is not None:api.budget.charge('owned_reader_open')
        else:BOOTSTRAP_IO['calls']+=1
        stream=path.open('rb',buffering=0)
        BOOTSTRAP_RETAINED.append(stream)
        if api is not None:api.budget.charge('owned_reader_read',read=cap+1)
        else:BOOTSTRAP_IO['calls']+=1;BOOTSTRAP_IO['requested']+=cap+1
        raw=stream.read(cap+1)
        need(len(raw)<=cap,'V1274_BOUNDED_READER_WIDTH')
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
    need(len(raw)==size and sha256(raw).hexdigest()==digest,'V1274_FROZEN_INPUT')
    return raw

def publisher():
    raw=exact(PUBLISHER,15435,'bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df')
    module=types.ModuleType('_v655_exact_publisher_for_V542')
    module.__file__=str(PUBLISHER);sys.modules[module.__name__]=module
    exec(compile(raw,str(PUBLISHER),'exec'),module.__dict__)
    module.HOST_PID=14520
    module.HOST_BORN=134413599898703617
    module.PARENTS += (
        (module.CODE/'G2_R47_PY312_SOURCE_ONLY_V1', 'ea66413a66410931720e1c00000001000000000000000000', '67d67c7cce77c477803681940ad316bf48bb59c607e6940cb60a8f25df680f36', 'S-1-5-32-544', True, 1179817, 0xD0156),
        (module.CODE/'G2_R47_PY312_SOURCE_ONLY_V1/r47_code', 'ea66413a66410931750e1c00000001000000000000000000', '67d67c7cce77c477803681940ad316bf48bb59c607e6940cb60a8f25df680f36', 'S-1-5-32-544', True, 1179817, 0xD0156),
    )
    return module

def rows(pub):
    record=json.loads(exact(HERE/'inputs.json',INPUT_SIZE,INPUT_SHA))
    need(record['schema']=='g2-v1274-r47-r1266-pair-publication/1' and record['formal_native_starts']==0 and
         record['automatic_retries']==0 and record['create_new_per_leaf']==1,'V1274_PLAN_SCOPE')
    values=record['entries']
    need([row['role'] for row in values]==list(LEAVES) and
         sum(row['frozen_source']['bytes'] for row in values)==record['body_bytes'],'V1274_INPUT_SET')
    for row in values:
        need(Path(row['protected_target'])==pub.CODE/LEAVES[row['role']] and
             row['desired_disposition']=='CREATE_NEW_ONLY','V1274_TARGET_SCOPE')
    return values

def api_for(pub):
    raw=exact(pub.SDK,187148,'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
    sdk=types.ModuleType('_v575_exact_sdk');sdk.__file__=str(pub.SDK);sys.modules[sdk.__name__]=sdk
    exec(compile(raw,str(pub.SDK),'exec'),sdk.__dict__)
    limits=sdk.default_limits()
    limits['R2'].update(work_calls=1024,tail_calls=256,work_read_bytes=5*1024*1024,tail_read_bytes=512*1024)
    limits['R3']['handles']=32
    limits['R4'].update(files=len(LEAVES)+2 if sys.argv[1]=='--publish' else 1,directories=0)
    limits['R6']['write_bytes']=2*1024*1024
    limits['R7']['retained_bytes']=2*1024*1024
    return sdk,sdk.Win32(sdk.new_budget(limits))

def raw_record(api,path,body):
    need(len(body)<=16384,'V1274_FINAL_RECORD_WIDTH')
    api.budget.creation('files')
    api.budget.charge('record_open_write_flush_close_reserved',calls=4,write=len(body),tail=True)
    api.budget.hold();stream=None;closed=False
    try:
        stream=path.open('xb',buffering=0)
        need(stream.write(body)==len(body),'V1274_RECORD_SHORT_WRITE')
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

def require_predecessor_bound(api):
    def from_reference(reference):
        raw=owned_read(api,Path(reference["path"]),reference["bytes"])
        need(len(raw)==reference["bytes"] and sha256(raw).hexdigest()==reference["sha256"],
             "V1274_PREDECESSOR_DIGEST")
        return json.loads(raw)
    previous=from_reference(PRIOR_READBACK_REF)
    verified=from_reference(SOURCE_PREFLIGHT_REF)
    ended=previous["independent_exit"]
    need(previous["state"]=="PASS_INDEPENDENT_READBACK_R47_REFUSAL_ARCHIVE_PAIR_ONLY" and
         previous["formal_native_starts"]==0 and len(previous["objects"])==2 and
         ended["native_exit"]==0 and ended["original_close_returned"] and ended["stdout_eof"] and ended["stderr_eof"],
         "V1274_PRIOR_PUBLICATION_ORIGINAL_REQUIRED")
    current=from_reference({'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V959_R47_R957_ONE_SOURCE_PUBLICATION_V1\\independent_readback.actual.json', 'bytes': 3380, 'sha256': 'ff6475696a594585a5879e285f1ff826e9b07cadafe84a3edf642c27e127d064'})
    control=from_reference({'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V997_R47_R997_FAILURE_FRAME_LIVE_CUTOFF_CONTROL_V1\\failure_frame_live_cutoff.actual.json', 'bytes': 4778, 'sha256': 'f01a1bfba7a118a11437a8b31d0fd8e22520bf7b4bfad6021462f23fb2225b80'})
    need(current["state"]=="PASS_INDEPENDENT_READBACK_R47_R957_SUPERVISOR_ONLY" and
         current["formal_native_starts"]==0 and current["independent_exit"]["native_exit"]==0 and
         current["independent_exit"]["original_close_returned"] and len(current["objects"])==1 and
         current["objects"][0]["sha256"]=="58c270928f05632c1ec98010de4ed0d2dd994f7c8394162fc6507a25f30bc16d",
         "V1274_R957_PROTECTED_PREDECESSOR")
    need(verified["state"]=="R997_DRAFT_BINDINGS_REFUSED_AT_EXISTING_RESOURCE_GATE" and
         verified["refusal"]=="RESOURCE_LIMIT_NOT_APPROVED" and verified["physical_supervisor_original_bound"] is False and
         verified["formal_R47_starts"]==verified["formal_native_starts"]==verified["protected_writes"]==0 and
         verified["source"]["sha256"]=="e7a4d60304e613f710bceaf03a354f0384cf0533447e6621c607dd9fdeb4dd59","V1274_R997_UNAPPROVED_SCOPE")
    need(control["state"]=="LOCAL_R997_EXACT_FAILURE_FRAME_AND_SAME_CLOCK_MARKER_VERIFIED" and
         control["local_supervisor"]["sha256"]==verified["source"]["sha256"] and
         control["archive_tail"]["state"]=="UNKNOWN_NO_RETRY" and control["archive_tail"]["same_attempt_marker"] is not None and
         control["formal_R47_starts"]==control["formal_native_starts"]==control["protected_writes"]==0,
         "V1274_R997_ORDINARY_CUTOFF_CONTROL")

    fixed=owned_read(api,HERE/'inputs.json',INPUT_SIZE)
    need(len(fixed)==INPUT_SIZE and sha256(fixed).hexdigest()==INPUT_SHA,'V1274_FROZEN_SCOPE')
    selected=json.loads(fixed)
    release=from_reference(selected['predecessor'])
    stop=from_reference(selected['decision_absent'])
    check=from_reference(selected['evidence'])
    source_pair=from_reference(selected['staging'])
    draft=from_reference(selected['draft'])
    current_inputs=from_reference(selected['current_inputs'])
    need(release['state']=='PASS_INDEPENDENT_READBACK_R47_R997_SUPERVISOR_ONLY'
         and release['independent_exit']['native_exit']==0 and release['independent_exit']['original_close_returned']
         and release['independent_exit']['stdout_eof'] and release['independent_exit']['stderr_eof']
         and release['objects'][0]['sha256']==source_pair['pairs']['supervisor']['predecessor']['sha256'],'V1274_ORIGINAL_RELEASE')
    need(stop['state']=='UNSIGNED_R1266_STOPPED_AT_EXISTING_RESOURCE_GATE' and stop['refusal']=='RESOURCE_LIMIT_NOT_APPROVED'
         and stop['physical_driver_original_bound'] is False and stop['physical_supervisor_original_bound'] is False
         and stop['formal_R47_starts']==stop['formal_native_starts']==stop['protected_writes']==0
         and source_pair['protected_publication'] is False and check['inspected_files']==50
         and check['totals']['both_exact']['close_returns']==16 and check['totals']['both_exact']['accepted']==933888
         and check['grid']['all_returned']==4 and all(v['now_unclosed']==0 for v in check['old_and_new'].values())
         and current_inputs['state']=='CURRENT_ORIGINALS_AND_WORKSPACE_PAIR_HELD' and len(current_inputs['records'])==160
         and draft['state']=='DRAFT_LINKS_AND_SIZING_ONLY' and draft['formal_dispatch_allowed'] is False,'V1274_PAIR_CONTROLS')
    for name,row in zip(('driver','supervisor'),selected['entries'],strict=True):
        pair=source_pair['pairs'][name]
        need(pair['local']==row['frozen_source'] and pair['proposed_path']==row['protected_target'] and
             pair['future_identity'] is None and stop['source' if name=='supervisor' else 'driver']==pair['local'],'V1274_PAIR_SOURCE')


def emit(api,value):
    text=json.dumps(value,ensure_ascii=True)
    need(len(text)+1<=16384,'V1274_STDOUT_WIDTH')
    api.budget.charge('diagnostic_print_flush',calls=2,write=len(text)+1,tail=True)
    print(text,flush=True)

def external_exit(pub,api,stack,ordinary):
    handle=stack.enter_context(api.open(EXIT_RECORD,0x80020080,share=1))
    facts=api.identity(handle,EXIT_RECORD)
    descriptor=api.descriptor(handle)
    allowed=api.allowed_mask(descriptor['raw'],ordinary)
    need(descriptor['owner']=='S-1-5-32-544' and descriptor['protected'] and
         descriptor['sha256']=='d2b1b68c9dd6b48e96c97e894e4dc2f4e2bbc0bf19bbbbc6d857c41e5d03a5d8' and
         allowed==1179817 and not allowed&0xD0156,'V1274_EXACT_DOTNET_WITNESS_AUTHORITY')
    need(0<facts['bytes']<=8192,'V1274_PROTECTED_EXIT_WIDTH')
    raw=api.read(handle,facts['bytes'])
    need(len(raw)==facts['bytes'] and not api.read(handle,1),'V1274_PROTECTED_EXIT_EOF')
    api.source_end_identity(handle,facts)
    value=json.loads(raw)
    source=owned_read(api,Path(__file__),32768)
    wrapper=owned_read(api,HERE/'publish_from_existing_console.ps1',32768)
    need(sha256(wrapper).hexdigest()==sys.argv[2],'V1274_READER_WRAPPER_PIN')
    need(value['schema']=='g2-v1274-protected-original-exit/1' and value['native_exit']==0 and
         value['parent_pid']==14520 and str(value['parent_created'])=='134413599898703617' and
         value['publisher_source_sha256']==sha256(source).hexdigest() and value['input_sha256']==INPUT_SHA and
         value['wrapper_source_sha256']==sys.argv[2] and int(value['child_pid'])>0 and
         int(value['child_exited'])>=int(value['child_created'])>0 and
         value['original_terminal'] is True and value['original_close_returned'] is True and
         value['stdout_eof'] and value['stderr_eof'] and not value['child_job'] and
         value['child_image']==str(pub.PYTHON),'V1274_TRUSTED_ORIGINAL_EXIT_REQUIRED')
    for lane,cap in (('stdout',16384),('stderr',8192)):
        path=HERE/('publisher.'+lane+'.raw')
        need(value[lane+'_path']==str(path),'V1274_OUTER_RAW_PATH')
        body=owned_read(api,path,cap)
        need(len(body)==value[lane+'_bytes'] and sha256(body).hexdigest()==value[lane+'_sha256'],
             'V1274_OUTER_RAW_CONTENT_BINDING')
    return value

def ordinary_preflight(pub,sdk,api,entries):
    need(not exists(api,PREFLIGHT),'V1274_PREFLIGHT_ALREADY_RECORDED')
    result={'schema':'g2-v1274-ordinary-startup-components-preflight/1','state':'UNKNOWN',
            'formal_native_starts':0,'protected_writes':0,'role_starts':0}
    try:
        with pub.ordinary_actor(sdk,api) as (actor,token),ExitStack() as stack:
            result['actor']=actor
            parents=pub.parents(api,stack,token)
            require_predecessor_bound(api)
            pub.strict_absence(api,EXIT_RECORD)
            for row in entries:pub.strict_absence(api,Path(row['protected_target']))
            sources=[pub.pin_source(api,stack,row['frozen_source']) for row in entries]
            need(len({row[1]['identity'] for row in sources})==len(LEAVES),'V1274_SOURCE_ALIAS')
            result['source_objects']=[{'role':row['role'],**source[1],
                                       'sha256':row['frozen_source']['sha256']}
                                      for row,source in zip(entries,sources,strict=True)]
            result['parents']=[row[2] for row in parents]
            for handle,before in sources:api.source_end_identity(handle,before)
        result['state']='PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY'
    except Exception as error:
        result['issue']={'type':type(error).__name__,'message':str(error)[:256]}
    retain_if_unknown(api)
    result['meter_snapshot_before_final_record']=api.budget.snapshot()
    result['final_record_suffix']={'file_creations':1,'selected_operations':4,'write_bytes':'actual final file length','stdout_selected_operations':2}
    record(api,PREFLIGHT,result)
    emit(api,{'state':result['state'],'path':str(PREFLIGHT)})
    return 0 if result['state'].startswith('PASS_') else 2

def publish(pub,sdk,api,entries):
    need(not any(exists(api,path) for path in (JOURNAL,OUTPUT,READBACK)),'V1274_ALREADY_ATTEMPTED')
    result={'schema':'g2-v1274-r47-r1266-pair-publication/1','state':'UNKNOWN_NO_RETRY',
            'formal_native_starts':0,'role_starts':0,'automatic_retries':0,
            'intents':0,'returned_creates':0,'objects':[]}
    journal=None;copy_facts_complete=False
    try:
        with ExitStack() as stack:
            console,result['original_console']=pub.attached_console(sdk,api,stack)
            result['publisher_identity']=api.fingerprint(types.SimpleNamespace(value=api.GetCurrentProcess()),expected_pid=os.getpid())
            ordinary=stack.enter_context(api.linked_ordinary_token())
            parents=pub.parents(api,stack,ordinary)
            require_predecessor_bound(api)
            pub.strict_absence(api,EXIT_RECORD)
            for row in entries:pub.strict_absence(api,Path(row['protected_target']))
            sources=[pub.pin_source(api,stack,row['frozen_source']) for row in entries]
            need(len({row[1]['identity'] for row in sources})==len(LEAVES),'V1274_SOURCE_ALIAS')
            api.budget.creation('files');api.budget.charge('journal_create')
            journal=JOURNAL.open('xb',buffering=0);api.budget.hold()
            pub.journal_event(api,journal,'BEGIN_WITH_PINNED_SOURCES',[source[1] for source in sources])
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
            for handle,expected,before in parents:
                need(pub.parent_facts(api,expected[0],handle,expected,ordinary)==before,'V1274_PARENT_CHANGED')
            for handle,before in sources:api.source_end_identity(handle,before)
            need(not api.wait(console,0) and api.fingerprint(console,expected_pid=pub.HOST_PID)==result['original_console'],
                 'V1274_ORIGINAL_CONSOLE_END')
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
        result['state']='PASS_PUBLICATION_R47_R1266_PAIR_ONLY'
    elif api.budget.retained or api.budget.live_handles:
        result['state']='UNKNOWN_CUSTODY_NO_RETRY'
    result['receipt_scope']='facts before own final-record flush/close; require bound independent native exit0'
    result['meter_snapshot_before_final_record']=api.budget.snapshot()
    result['final_record_suffix']={'file_creations':1,'selected_operations':4,'write_bytes':'actual final file length','stdout_selected_operations':2}
    # A qualified preflight refusal creates no attempt slot or final record.
    if journal is not None:record(api,OUTPUT,result)
    emit(api,result)
    retain_if_unknown(api)
    return 0 if result['state']=='PASS_PUBLICATION_R47_R1266_PAIR_ONLY' else 2

def independent_readback(pub,sdk,api,entries):
    need(not exists(api,READBACK),'V1274_READBACK_ALREADY_RECORDED')
    raw=owned_read(api,OUTPUT,16384)
    need(len(raw)<=16384,'V1274_PUBLICATION_RECORD_WIDTH')
    before=json.loads(raw)
    need(before['state']=='PASS_PUBLICATION_R47_R1266_PAIR_ONLY' and before['intents']==len(LEAVES) and
         before['returned_creates']==len(LEAVES) and len(before['objects'])==len(LEAVES) and before['formal_native_starts']==0,
         'V1274_PUBLICATION_NOT_COMPLETE')
    result={'schema':'g2-v1274-r47-r1266-pair-independent-readback/1','state':'UNKNOWN_NO_RETRY',
            'publication_sha256':sha256(raw).hexdigest(),'objects':[],'formal_native_starts':0}
    with pub.ordinary_actor(sdk,api) as (actor,ordinary),ExitStack() as stack:
        result['actor']=actor;parents=pub.parents(api,stack,ordinary)
        require_predecessor_bound(api)
        independent_exit=external_exit(pub,api,stack,ordinary)
        need(independent_exit['publication_path']==str(OUTPUT) and independent_exit['publication_sha256']==sha256(raw).hexdigest() and
             independent_exit['child_pid']==before['publisher_identity']['pid'] and
             str(independent_exit['child_created'])==str(before['publisher_identity']['created']),'V1274_ORIGINAL_PUBLICATION_JOIN')
        result['independent_exit']=independent_exit
        for row,prior in zip(entries,before['objects'],strict=True):
            path=Path(row['protected_target']);source=row['frozen_source']
            handle=stack.enter_context(api.open(path,0x80020080,share=1))
            actual=pub.target_facts(api,handle,path,ordinary)
            need(prior['role']==row['role'] and actual['identity']==prior['identity'] and
                 actual['bytes']==source['bytes'] and actual['descriptor_sha256']==prior['descriptor_sha256'] and
                 pub.hash_exact(api,handle,source['bytes'])==source['sha256']==prior['sha256'],
                 'V1274_ACTUAL_INDEPENDENT_READBACK')
            api.source_end_identity(handle,actual)
            result['objects'].append({'role':row['role'],**actual,'sha256':source['sha256'],'eof':True})
        for handle,expected,prior in parents:
            need(pub.parent_facts(api,expected[0],handle,expected,ordinary)==prior,'V1274_READBACK_PARENT_CHANGED')
    retain_if_unknown(api)
    result['state']='PASS_INDEPENDENT_READBACK_R47_R1266_PAIR_ONLY'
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
              all(c in '0123456789abcdef' for c in sys.argv[2])),'V1274_MODE')
        pub=publisher()
        need(Path(sys.executable)==pub.PYTHON and sys.flags.isolated and sys.flags.no_site and
             sys.dont_write_bytecode and sys.flags.utf8_mode,'V1274_PYTHON_FLAGS')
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
