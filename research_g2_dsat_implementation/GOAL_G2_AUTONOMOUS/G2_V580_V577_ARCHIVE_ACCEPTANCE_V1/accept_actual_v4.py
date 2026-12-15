"""Read-only acceptance of the one candidate's protected terminal joins."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent.parent/'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1';BASE=HERE.parent
DIRECTORY=BASE/'G2_NATIVE_FORMAL_ATTEMPT_577'
CODE=Path(r'D:\G2-CC02-FormalHostCode-V1')
WITNESS=CODE/'g2_private_observer_entry_v577.exit.json'
def require(value,label):
    if not value:raise ValueError(label)
def exact(path,size,digest):
    with path.open('rb',buffering=0) as source:body=source.read(size+1)
    require(len(body)==size and sha256(body).hexdigest()==digest,'ACCEPT_EXACT_SOURCE')
    return body
sdk_path=CODE/'cc02_windows_host_1a8397bec67994ad.py'
raw=exact(sdk_path,187148,'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
sdk=types.ModuleType('_v577_accept_sdk');sdk.__file__=str(sdk_path);sys.modules[sdk.__name__]=sdk
exec(compile(raw,str(sdk_path),'exec'),sdk.__dict__)
limits=sdk.default_limits();limits['R2'].update(work_read_bytes=8*1024*1024,tail_read_bytes=2*1024*1024)
api=sdk.Win32(sdk.new_budget(limits))

def read_bound(stack,path,cap,private=False):
    handle=stack.enter_context(api.open(path,0x80020080,share=1))
    identity=api.identity(handle,path)
    require(0<=identity['bytes']<=cap,'ACCEPT_FILE_WIDTH')
    body=bytearray();left=identity['bytes']
    while left:
        width=min(left,65536);part=api.read(handle,width);require(len(part)==width,'ACCEPT_SHORT_READ');body.extend(part);left-=width
    require(not api.read(handle,1),'ACCEPT_EOF')
    api.source_end_identity(handle,identity)
    return handle,identity,bytes(body)

"""Read-only additions to V577's terminal verifier; never creates a subject role."""
def verify_observer_record(record, actual, raw):
    require(record['path'] == str(DIRECTORY/'observer.result.json') and
            record['identity'] == actual['identity'] and
            record['bytes'] == actual['bytes'] == len(raw) and
            record['sha256'] == sha256(raw).hexdigest(), 'ACCEPT_OBSERVER_ORIGINAL_RECORD')

def verify_archive_graph(held, package, witness, manager, observer, native,
                         manager_raw, observer_raw, stdout_raw, stderr_raw):
    import struct

    def instance(row):
        return int(row['pid']), str(row['created']), row['image']

    def terminal(birth, ended, label):
        require(instance(birth) == instance(ended) and int(birth['exited']) == 0 and
                int(ended['exited']) >= int(ended['created']) and
                not birth['in_job'] and not ended['in_job'], label)

    archives = {}

    def archive(label, record, leaf, cap):
        path = DIRECTORY / leaf
        require(record['path'] == str(path) and record['EOF'] is True,
                'ARCHIVE_PATH_AND_EOF_' + label)
        handle, actual, raw = read_bound(held, path, cap)
        require(len(raw) == record['bytes'] and sha256(raw).hexdigest() == record['sha256'],
                'ARCHIVE_CONTENT_' + label)
        if 'identity' in record:
            require(actual['identity'] == record['identity'], 'ARCHIVE_ID_' + label)
        archives[label] = {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest(),
                           'identity': actual['identity'], 'EOF': True}
        return raw

    require(len(stdout_raw) == witness['stdout_bytes'] and len(stderr_raw) == witness['stderr_bytes'] and
            not stderr_raw, 'ARCHIVE_OUTER_RAW_LENGTHS')
    require(manager['observer_exit'] == 0 and manager['owned_tree_adopted'] is True and
            observer['commit_messages'] == 0 and observer['start_messages'] == 0 and
            manager['formal_native_starts'] == observer['formal_native_starts'] == 0 and
            manager['automatic_retries'] == observer['automatic_retries'] == 0,
            'ARCHIVE_ROLE_COUNTS_AND_ADOPTION')
    for role in ('observer', 'issuer', 'entry'):
        terminal(manager[role + '_birth'], manager[role + '_terminal'], 'ARCHIVE_MANAGER_' + role)
    for role in ('issuer', 'entry'):
        terminal(observer[role + '_birth'], observer[role + '_terminal'], 'ARCHIVE_OBSERVER_' + role)
        require(instance(manager[role + '_birth']) == instance(observer[role + '_birth']),
                'ARCHIVE_ORIGINAL_INSTANCE_JOIN_' + role)
    require(instance(manager['observer_birth']) == instance(observer['host']['process']) and
            manager['observer_birth']['image'] == r'C:\Program Files\Python314\python.exe' and
            witness['child_image'] == r'C:\Program Files\Python314\python.exe' and
            int(witness['child_exited']) >= int(manager['observer_terminal']['exited']),
            'ARCHIVE_OBSERVER_MANAGER_TERMINAL_JOIN')

    management_stdout = archive('observer_stdout', manager['stdout'], 'management.observer.stdout.raw', 32768)
    management_stderr = archive('observer_stderr', manager['stderr'], 'management.observer.stderr.raw', 8192)
    issuer_stdout = archive('issuer_stdout', observer['issuer_stdout'], 'observer.issuer.stdout.raw', 16384)
    issuer_stderr = archive('issuer_stderr', observer['issuer_stderr'], 'observer.issuer.stderr.raw', 8192)
    require(not management_stderr and not issuer_stderr, 'ARCHIVE_EXPECTED_EMPTY_STDERR')
    messages = [json.loads(line) for line in management_stdout.splitlines() if line]
    require(len(messages) == 2 and messages[0]['event'] == 'OWNED_TREE_OFFER' and
            messages[1]['state'] == observer['state'] and
            messages[1]['path'] == str(DIRECTORY / 'observer.result.json'), 'ARCHIVE_OBSERVER_MESSAGE_GRAPH')
    offer = messages[0]
    for role in ('issuer', 'entry'):
        birth = manager[role + '_birth']
        require(offer[role + '_pid'] == birth['pid'] and str(offer[role + '_created']) == str(birth['created']),
                'ARCHIVE_ADOPTION_OFFER_' + role)
    native_messages = [json.loads(line) for line in issuer_stdout.splitlines() if line]
    require(len(native_messages) == 2 and native_messages[0] == observer['source_native_birth'] and
            native_messages[0]['event'] == 'ENTRY_BORN_SUSPENDED' and native_messages[1] == native,
            'ARCHIVE_NATIVE_MESSAGE_GRAPH')
    birth_event = native_messages[0]
    require(birth_event['pid'] == manager['entry_birth']['pid'] and
            birth_event['created'] == str(manager['entry_birth']['created']) and
            birth_event['issuer_pid'] == manager['issuer_birth']['pid'] and
            birth_event['issuer_created'] == str(manager['issuer_birth']['created']) and
            birth_event['source_guards_live'] is True and birth_event['issuer_same_backing'] is True,
            'ARCHIVE_NATIVE_BIRTH_JOIN')

    trace_path = DIRECTORY / 'issuer.trace.prefix.bin'
    _, trace_id, trace_raw = read_bound(held, trace_path, 1024 * 1024)
    require(trace_id['identity'] == native['trace_file_id'] == observer['trace']['identity'] and
            len(trace_raw) == native['trace_prefix_rows'] * 56 == observer['trace']['bytes'] and
            sha256(trace_raw).hexdigest() == native['trace_sha256'] == observer['trace']['sha256'],
            'ARCHIVE_NATIVE_TRACE_BINDING')
    trace_type = struct.Struct('<HBBIIII4xQQQQ')
    require(trace_type.size == 56 and len(trace_raw) % 56 == 0, 'ARCHIVE_NATIVE_TRACE_ABI')
    reads = [row for row in trace_type.iter_unpack(trace_raw) if row[0] == 6 and row[6] > 0]
    ack = (json.dumps({'op': 'ACK_ORIGINAL', 'pid': manager['entry_birth']['pid'],
                      'created': str(manager['entry_birth']['created'])}, separators=(',', ':')) + '\n').encode('ascii')
    refusal = b'{"op":"NO_COMMIT_CANDIDATE_REFUSAL"}\n'
    lengths = [len(ack), len(refusal)]
    require(len(reads) >= 2 and [row[4] for row in reads[-2:]] == lengths and
            [row[6] for row in reads[-2:]] == lengths and
            all(row[2] == 2 and row[3] == 0 and row[7] == 1 for row in reads[-2:]),
            'ARCHIVE_TWO_DISTINCT_CONTROL_READS')
    require(observer['control_frame_proof']['expected_lengths'] == lengths and
            observer['control_frame_proof']['actual_last_read_requests'] == lengths and
            observer['control_frame_proof']['actual_last_transfers'] == lengths,
            'ARCHIVE_CONTROL_REPORT_AGREES')
    archives['issuer_trace'] = {'path': str(trace_path), 'identity': trace_id['identity'],
                                'bytes': len(trace_raw), 'sha256': sha256(trace_raw).hexdigest()}
    expected_input = exact(Path(package['source_inputs']['path']), package['source_inputs']['bytes'],
                           package['source_inputs']['sha256'])
    frozen = json.loads(expected_input)
    guard = manager['source_guard_before_observer_create']
    require(guard['files'] == len(frozen['runtime_sources']) == frozen['runtime_source_count'] and
            guard['body_bytes'] == sum(row['bytes'] for row in frozen['runtime_sources']) and
            guard['private_code_set'] is True and observer['unknown_code_paths'] == [],
            'ARCHIVE_FROZEN_SOURCE_WINDOW')
    require(manager['meter_snapshot_before_final_record']['live_handles'] == 1 and
            observer['meter_snapshot_before_final_record']['live_handles'] == 0,
            'ARCHIVE_PRE_FINAL_KNOWN_HANDLE_COUNTS')
    return {'state': 'PASS_SCOPED_RAW_ARCHIVE_AND_ORIGINAL_INSTANCE_GRAPH', 'archives': archives,
            'control_read_lengths': lengths,
            'pre_snapshot_handles': {'management': 1, 'observer': 0},
            'source_window_files': guard['files'], 'source_window_body_bytes': guard['body_bytes'],
            'Entry_stream_scope': observer['Entry_stream_scope'],
            'formal_G4_qualified': False, 'formal_native_starts': 0,
            'limits': ['never-resumed Entry; its own EOF is outside this refusal scope',
                       'trusted manager bootstrap and full consumed-code/preinit proof remain separate',
                       'all-owner R1-R8 and final recorder suffix still require their joint accounting']}


def main():
    require(sys.argv[1:]==['--accept-once'],'ACCEPT_MODE')
    package=json.loads((HERE/'console.capture.frozen.v2.json').read_text(encoding='utf-8'))
    with ExitStack() as held:
        self_=types.SimpleNamespace(value=api.GetCurrentProcess());token=api.token(self_)
        require(token['elevated']==0 and token['type']==1 and not token['appcontainer'],'ACCEPT_ORDINARY_SUBJECT')
        first=sdk.wintypes.HANDLE();second=sdk.wintypes.HANDLE()
        import ctypes
        api.budget.charge('accept_OpenProcessToken')
        api.win(api.OpenProcessToken(self_.value,10,ctypes.byref(first)),'own token')
        source=held.enter_context(sdk.OwnedHandle(api,first.value,'accept_primary'))
        api.budget.charge('accept_DuplicateTokenEx')
        api.win(api.DuplicateTokenEx(source.value,8,None,1,2,ctypes.byref(second)),'ordinary identification')
        ordinary=held.enter_context(sdk.OwnedHandle(api,second.value,'accept_identification'))
        witness_handle,witness_id,witness_raw=read_bound(held,WITNESS,8192)
        descriptor=api.descriptor(witness_handle);mask=api.allowed_mask(descriptor['raw'],ordinary)
        require(descriptor['owner']=='S-1-5-32-544' and descriptor['protected'] and mask==1179817 and
                descriptor['sha256']=='d2b1b68c9dd6b48e96c97e894e4dc2f4e2bbc0bf19bbbbc6d857c41e5d03a5d8',
                'ACCEPT_PROTECTED_WITNESS_AUTHORITY')
        witness=json.loads(witness_raw)
        require(witness['schema']=='g2-v577-protected-original-exit/1' and witness['native_exit']==0 and
                witness['publisher_source_sha256']==package['management']['sha256'] and
                witness['wrapper_source_sha256']==package['wrapper']['sha256'] and
                witness['input_sha256']==package['source_inputs']['sha256'] and
                witness['parent_pid']==30756 and str(witness['parent_created'])=='134406621264898708' and
                witness['original_terminal'] and witness['original_close_returned'] and
                witness['stdout_eof'] and witness['stderr_eof'] and not witness['child_job'],'ACCEPT_TERMINAL_BINDINGS')
        _,manager_id,manager_raw=read_bound(held,DIRECTORY/'management.result.json',32768)
        _,stdout_id,stdout_raw=read_bound(held,HERE/'host.stdout.raw',16384)
        _,stderr_id,stderr_raw=read_bound(held,HERE/'host.stderr.raw',8192)
        require(witness['publication_path']==str(DIRECTORY/'management.result.json') and
                witness['publication_sha256']==sha256(manager_raw).hexdigest() and
                witness['stdout_path']==str(HERE/'host.stdout.raw') and
                witness['stderr_path']==str(HERE/'host.stderr.raw') and
                witness['stdout_sha256']==sha256(stdout_raw).hexdigest() and
                witness['stderr_sha256']==sha256(stderr_raw).hexdigest(),'ACCEPT_ORIGINAL_CONTENT_BINDINGS')
        manager=json.loads(manager_raw)
        require(json.loads(stdout_raw)==manager and manager['state']=='PASS_CANDIDATE_PRIVATE_HOST_AND_ENTRY_REFUSAL' and
                manager['management_host_pid']==witness['child_pid'] and
                str(manager['manager']['process']['created'])==str(witness['child_created']),'ACCEPT_MANAGER_ORIGINAL')
        _,observer_id,observer_raw=read_bound(held,DIRECTORY/'observer.result.json',32768)
        verify_observer_record(manager['observer_result'],observer_id,observer_raw)
        observer=json.loads(observer_raw);native=observer['native']
        require(observer['state']=='PASS_CANDIDATE_PRIVATE_ENTRY_BIRTH_REFUSAL' and
                native['entry_creates']==1 and native['entry_resumes']==0 and native['entry_terminal'] and
                native['entry_exit']==92 and not native['issue'] and not native['committed'] and
                not native['post_commit_start_approved'] and native['closed'] and native['trace_exported'] and
                observer['issuer_exit']==2 and observer['entry_exit']==92,'ACCEPT_CANDIDATE_REFUSAL')
        require(observer['control_frame_proof']['expected_lengths']==observer['control_frame_proof']['actual_last_read_requests'] and
                observer['control_frame_proof']['expected_lengths']==observer['control_frame_proof']['actual_last_transfers'],
                'ACCEPT_CONTROL_FRAME_PROOF')
        archive_graph=verify_archive_graph(held,package,witness,manager,observer,native,manager_raw,observer_raw,stdout_raw,stderr_raw)
        rechecks=[(witness_handle,witness_id)]
        result={'schema':'g2-v577-one-candidate-independent-acceptance/1',
            'state':'PASS_SCOPED_PRIVATE_HOST_ENTRY_REFUSAL_AND_ARCHIVE_GRAPH','formal_native_starts':0,'formal_native_remaining':1,
            'private_observer':manager['observer_birth'],'issuer':manager['issuer_birth'],'entry':manager['entry_birth'],
            'exits':{'management':0,'observer':manager['observer_exit'],'issuer':manager['issuer_exit'],'entry':manager['entry_exit']},
            'Entry_resumes':0,'Commit_messages':0,'formal_G4_qualified':False,
            'archive_graph':archive_graph,
            'control_frames':observer['control_frame_proof'],'source_guard':manager['source_guard_before_observer_create'],
            'issuer_R5_observation':observer.get('R5_issuer_observation'),
            'observer_R5_observation':manager.get('R5_observer_observation'),
            'records':{'protected_exit':{'path':str(WITNESS),**witness_id,'sha256':sha256(witness_raw).hexdigest()},
                       'management':{'path':str(DIRECTORY/'management.result.json'),**manager_id,'sha256':sha256(manager_raw).hexdigest()},
                       'observer':{'path':str(DIRECTORY/'observer.result.json'),**observer_id,'sha256':sha256(observer_raw).hexdigest()}},
            'scope_limits':'same-build candidate only; Entry never resumed, ROOT/S/P absent; bootstrap/consumed-code/full R1-R8/formal execution remain OPEN'}
        for h,before in rechecks:api.source_end_identity(h,before)
    require(not api.budget.retained and api.budget.live_handles==0,'ACCEPT_CLOSE')
    result['meter_snapshot_before_record']=api.budget.snapshot()
    path=HERE/'acceptance.actual.v4.json'
    with path.open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=True,indent=2)
    print(json.dumps({'state':result['state'],'formal_native_starts':0,'formal_native_remaining':1}),flush=True)
    return 0

if __name__=='__main__':raise SystemExit(main())
