"""In-memory corruption controls for the cold verifier; no subject processes or files."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import struct
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
DIRECTORY = BASE / 'G2_NATIVE_FORMAL_ATTEMPT_577'
INPUT = BASE / 'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1/inputs.frozen.v4.json'
INPUT_RAW = INPUT.read_bytes()
PLAN = json.loads(INPUT_RAW)

def need(value, label):
    if not value:
        raise ValueError(label)

def serialized(value):
    return (json.dumps(value, separators=(',', ':')) + '\n').encode('ascii')

def fixture():
    def birth(pid, created, image):
        return {'pid':pid, 'created':created, 'image':image, 'exited':0, 'in_job':False}
    obs_birth = birth(101, 100, r'C:\Program Files\Python314\python.exe')
    issuer_birth = birth(102, 110, r'D:\G2-CC02-FormalHostCode-V1\g2_native_source_issuer_v572.exe')
    entry_birth = birth(103, 120, r'D:\G2-CC02-FormalHostCode-V1\g2_native_entry_authority_v572.exe')
    manager = {'observer_birth':obs_birth, 'issuer_birth':issuer_birth, 'entry_birth':entry_birth,
               'observer_exit':0, 'owned_tree_adopted':True, 'formal_native_starts':0, 'automatic_retries':0,
               'source_guard_before_observer_create':{'files':len(PLAN['runtime_sources']),
                   'body_bytes':sum(row['bytes'] for row in PLAN['runtime_sources']), 'private_code_set':True},
               'meter_snapshot_before_final_record':{'live_handles':1}}
    for role, end in (('observer', 300), ('issuer', 250), ('entry', 240)):
        manager[role+'_terminal'] = {**manager[role+'_birth'], 'exited':end}
    observer = {'state':'PASS_CANDIDATE_PRIVATE_ENTRY_BIRTH_REFUSAL', 'issuer_birth':deepcopy(issuer_birth),
                'entry_birth':deepcopy(entry_birth), 'issuer_terminal':deepcopy(manager['issuer_terminal']),
                'entry_terminal':deepcopy(manager['entry_terminal']), 'host':{'process':deepcopy(obs_birth)},
                'commit_messages':0, 'start_messages':0, 'formal_native_starts':0, 'automatic_retries':0,
                'unknown_code_paths':[], 'meter_snapshot_before_final_record':{'live_handles':0},
                'Entry_stream_scope':'never-resumed Entry; own EOF outside this refusal scope'}
    event = {'event':'ENTRY_BORN_SUSPENDED', 'pid':103, 'created':'120', 'issuer_pid':102,
             'issuer_created':'110', 'source_guards_live':True, 'issuer_same_backing':True}
    observer['source_native_birth'] = deepcopy(event)
    ack = serialized({'op':'ACK_ORIGINAL', 'pid':103, 'created':'120'})
    refusal = serialized({'op':'NO_COMMIT_CANDIDATE_REFUSAL'})
    row_type = struct.Struct('<HBBIIII4xQQQQ')
    trace = b''.join(row_type.pack(6,0,2,0,len(raw),0,len(raw),1,1,2,1234) for raw in (ack,refusal))
    native = {'trace_file_id':'MODEL_TRACE_ID', 'trace_prefix_rows':2, 'trace_sha256':sha256(trace).hexdigest()}
    observer['trace'] = {'identity':'MODEL_TRACE_ID','bytes':len(trace),'sha256':sha256(trace).hexdigest()}
    lengths = [len(ack), len(refusal)]
    observer['control_frame_proof'] = {'expected_lengths':lengths[:], 'actual_last_read_requests':lengths[:],
                                       'actual_last_transfers':lengths[:]}
    offer = {'event':'OWNED_TREE_OFFER', 'issuer_pid':102, 'issuer_created':'110', 'entry_pid':103,
             'entry_created':'120'}
    final = {'state':observer['state'],'path':str(DIRECTORY/'observer.result.json')}
    bodies = {'management.observer.stdout.raw':serialized(offer)+serialized(final),
              'management.observer.stderr.raw':b'', 'observer.issuer.stdout.raw':serialized(event)+serialized(native),
              'observer.issuer.stderr.raw':b'', 'issuer.trace.prefix.bin':trace}
    ids = {name:('MODEL_'+name) for name in bodies}
    ids['issuer.trace.prefix.bin'] = 'MODEL_TRACE_ID'
    def record(name):
        raw=bodies[name]
        return {'path':str(DIRECTORY/name),'bytes':len(raw),'sha256':sha256(raw).hexdigest(),'EOF':True}
    manager['stdout']=record('management.observer.stdout.raw');manager['stderr']=record('management.observer.stderr.raw')
    observer['issuer_stdout']=record('observer.issuer.stdout.raw');observer['issuer_stderr']=record('observer.issuer.stderr.raw')
    package={'source_inputs':{'path':str(INPUT),'bytes':len(INPUT_RAW),'sha256':sha256(INPUT_RAW).hexdigest()}}
    witness={'stdout_bytes':2,'stderr_bytes':0,'child_image':obs_birth['image'],'child_exited':'400'}
    return {'package':package,'witness':witness,'manager':manager,'observer':observer,'native':native,
            'bodies':bodies,'ids':ids}

def evaluate(data):
    module=types.ModuleType('_archive_controls_memory_only')
    def read_bound(held,path,cap):
        need(path.parent==DIRECTORY,'MODEL_FIXED_PARENT')
        raw=data['bodies'][path.name]
        need(len(raw)<=cap,'MODEL_CAP')
        return None,{'identity':data['ids'][path.name],'bytes':len(raw)},raw
    def exact(path,size,digest):
        need(path==INPUT and size==len(INPUT_RAW) and digest==sha256(INPUT_RAW).hexdigest(),'MODEL_FROZEN_INPUT')
        return INPUT_RAW
    module.__dict__.update(require=need,read_bound=read_bound,exact=exact,Path=Path,json=json,
                           sha256=sha256,DIRECTORY=DIRECTORY)
    source=(HERE/'archive_checks_v2.py').read_bytes()
    exec(compile(source,str(HERE/'archive_checks_v2.py'),'exec'),module.__dict__)
    return module.verify_archive_graph(None,data['package'],data['witness'],data['manager'],data['observer'],
                                       data['native'],b'{}',b'{}',b'{}',b'')

rows=[]
good=fixture();result=evaluate(good)
need(result['formal_G4_qualified'] is False,'MODEL_SCOPE_PRESERVED')
rows.append({'case':'consistent_in_memory_graph','result':'ACCEPTED_MODEL_ONLY'})

def rejected(name, change, expected):
    data=fixture();change(data)
    try:evaluate(data)
    except (ValueError,KeyError) as error:
        need(str(error)==expected or expected in str(error), name+':'+str(error))
        rows.append({'case':name,'result':'REJECTED_AS_EXPECTED','issue':str(error)})
    else:raise AssertionError(name+'_FALSE_ACCEPT')

rejected('stdout_corruption',lambda d:d['bodies'].__setitem__('observer.issuer.stdout.raw',d['bodies']['observer.issuer.stdout.raw']+b'x'), 'ARCHIVE_CONTENT_issuer_stdout')
rejected('same_pid_reused_creation',lambda d:d['observer']['entry_birth'].__setitem__('created',121),'ARCHIVE_OBSERVER_entry')
rejected('missing_raw_stderr',lambda d:d['bodies'].pop('observer.issuer.stderr.raw'),'observer.issuer.stderr.raw')
rejected('unconfirmed_eof',lambda d:d['manager']['stdout'].__setitem__('EOF',False),'ARCHIVE_PATH_AND_EOF_observer_stdout')
rejected('trace_same_bytes_wrong_file_id',lambda d:d['ids'].__setitem__('issuer.trace.prefix.bin','MODEL_OTHER_ID'),'ARCHIVE_NATIVE_TRACE_BINDING')
rejected('reported_control_length_tamper',lambda d:d['observer']['control_frame_proof']['actual_last_transfers'].__setitem__(1,1),'ARCHIVE_CONTROL_REPORT_AGREES')
rejected('unleased_source_path',lambda d:d['observer']['unknown_code_paths'].append('MODEL_UNLEASED.py'),'ARCHIVE_FROZEN_SOURCE_WINDOW')
rejected('unreleased_pre_final_handle',lambda d:d['observer']['meter_snapshot_before_final_record'].__setitem__('live_handles',1),'ARCHIVE_PRE_FINAL_KNOWN_HANDLE_COUNTS')
join_module=types.ModuleType('_record_join_controls_memory_only')
join_module.__dict__.update(require=need,Path=Path,sha256=sha256,DIRECTORY=DIRECTORY)
exec(compile((HERE/'archive_checks_v2.py').read_bytes(),str(HERE/'archive_checks_v2.py'),'exec'),join_module.__dict__)
record_raw=b'{}'
record={'path':str(DIRECTORY/'observer.result.json'),'identity':'MODEL_ORIGINAL_OBSERVER_RESULT',
        'bytes':len(record_raw),'sha256':sha256(record_raw).hexdigest()}
original={'identity':'MODEL_ORIGINAL_OBSERVER_RESULT','bytes':len(record_raw)}
join_module.verify_observer_record(record,original,record_raw)
rows.append({'case':'original_observer_result_join','result':'ACCEPTED_MODEL_ONLY'})
for case,actual in (('byte_identical_observer_result_replacement',{'identity':'MODEL_REPLACEMENT_OBSERVER_RESULT','bytes':2}),
                    ('observer_result_length_mismatch',{'identity':'MODEL_ORIGINAL_OBSERVER_RESULT','bytes':3})):
    try:join_module.verify_observer_record(record,actual,record_raw)
    except ValueError as error:
        need(str(error)=='ACCEPT_OBSERVER_ORIGINAL_RECORD',case)
        rows.append({'case':case,'result':'REJECTED_AS_EXPECTED','issue':str(error)})
    else:raise AssertionError(case+'_FALSE_ACCEPT')
report={'schema':'g2-v580-archive-verifier-memory-controls/2','state':'PASS_DETERMINISTIC_CORRUPTION_CONTROLS',
        'evaluation_type':'simulation_only','cases':rows,'candidate_process_starts':0,'actual_V577_evidence_validated':False,
        'scope':'archive helper predicates only; no OS identity/descriptor implementation or live subject claim'}
with (HERE/'controls.simulation.actual.v2.json').open('x',encoding='utf-8') as out:json.dump(report,out,indent=2)
print(json.dumps(report))
