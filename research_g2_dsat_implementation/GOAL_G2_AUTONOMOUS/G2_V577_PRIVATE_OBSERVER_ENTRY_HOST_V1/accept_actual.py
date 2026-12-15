"""Read-only acceptance of the one candidate's protected terminal joins."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent;BASE=HERE.parent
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
        _,stdout_id,stdout_raw=read_bound(held,HERE/'publisher.stdout.raw',16384)
        _,stderr_id,stderr_raw=read_bound(held,HERE/'publisher.stderr.raw',8192)
        require(witness['publication_path']==str(DIRECTORY/'management.result.json') and
                witness['publication_sha256']==sha256(manager_raw).hexdigest() and
                witness['stdout_path']==str(HERE/'publisher.stdout.raw') and
                witness['stderr_path']==str(HERE/'publisher.stderr.raw') and
                witness['stdout_sha256']==sha256(stdout_raw).hexdigest() and
                witness['stderr_sha256']==sha256(stderr_raw).hexdigest(),'ACCEPT_ORIGINAL_CONTENT_BINDINGS')
        manager=json.loads(manager_raw)
        require(json.loads(stdout_raw)==manager and manager['state']=='PASS_CANDIDATE_PRIVATE_HOST_AND_ENTRY_REFUSAL' and
                manager['management_host_pid']==witness['child_pid'] and
                str(manager['manager']['process']['created'])==str(witness['child_created']),'ACCEPT_MANAGER_ORIGINAL')
        _,observer_id,observer_raw=read_bound(held,DIRECTORY/'observer.result.json',32768)
        require(manager['observer_result']['sha256']==sha256(observer_raw).hexdigest(),'ACCEPT_OBSERVER_RESULT_SHA')
        observer=json.loads(observer_raw);native=observer['native']
        require(observer['state']=='PASS_CANDIDATE_PRIVATE_ENTRY_BIRTH_REFUSAL' and
                native['entry_creates']==1 and native['entry_resumes']==0 and native['entry_terminal'] and
                native['entry_exit']==92 and not native['issue'] and not native['committed'] and
                not native['post_commit_start_approved'] and native['closed'] and native['trace_exported'] and
                observer['issuer_exit']==2 and observer['entry_exit']==92,'ACCEPT_CANDIDATE_REFUSAL')
        require(observer['control_frame_proof']['expected_lengths']==observer['control_frame_proof']['actual_last_read_requests'] and
                observer['control_frame_proof']['expected_lengths']==observer['control_frame_proof']['actual_last_transfers'],
                'ACCEPT_CONTROL_FRAME_PROOF')
        rechecks=[(witness_handle,witness_id)]
        result={'schema':'g2-v577-one-candidate-independent-acceptance/1',
            'state':'PASS_SCOPED_PRIVATE_HOST_AND_ENTRY_REFUSAL','formal_native_starts':0,'formal_native_remaining':1,
            'private_observer':manager['observer_birth'],'issuer':manager['issuer_birth'],'entry':manager['entry_birth'],
            'exits':{'management':0,'observer':manager['observer_exit'],'issuer':manager['issuer_exit'],'entry':manager['entry_exit']},
            'Entry_resumes':0,'Commit_messages':0,'formal_G4_qualified':False,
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
    path=HERE/'acceptance.actual.json'
    with path.open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=True,indent=2)
    print(json.dumps({'state':result['state'],'formal_native_starts':0,'formal_native_remaining':1}),flush=True)
    return 0

if __name__=='__main__':raise SystemExit(main())
