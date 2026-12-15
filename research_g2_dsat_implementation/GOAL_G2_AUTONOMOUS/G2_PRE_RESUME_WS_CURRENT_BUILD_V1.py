"""One current-source pre-resume working-set adapter control; no Job is created.

Reuses the already qualified R5 native call/ABI definitions. Process-only
settings remain distinct from anti-relaxation and whole-tree enforcement.
"""
import ast,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
D=R/'G2_PRE_RESUME_WS_CURRENT_BUILD_V1';assert not D.exists()
old=R/'R5_HARD_WORKING_SET_COMPONENT_V1.py.txt';raw=old.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='3cc6c111b1593e4f3e1c020bd258b23611570020665f6177f507f1398ef2e95d'
text=raw.decode();prefix=text[:text.index('def child():')]
prefix=prefix.replace('self.work_calls < 384','self.work_calls < 4096')
# Existing completed definition code only; old main/arm/child are never called.
exec(compile(prefix,'<qualified R5 definitions, current independent scope>','exec'),globals())
OUT=D;PYTHON=r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe'
MINIMUM,MAXIMUM,TOUCH=204800,33554432,50331648
CHILD=r'''import _sha2,json,sys
from pathlib import Path
root=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20')
raw=(root/'g2_platform_abi.cp312-win_amd64.pyd').read_bytes()
assert _sha2.sha256(raw).hexdigest()=='b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f'
sys.path.insert(0,str(root));import g2_platform_abi as a
def call(op,*args):
 f=a.Frame();a.invoke(f,op,args);v=f.snapshot();f.ack();return v
h=call(11)['raw_return']
def working():
 lo,hi,fl=bytearray(8),bytearray(8),bytearray(4)
 assert call(33,h,lo,hi,fl)['raw_return']==1
 return {'minimum':int.from_bytes(lo,'little'),'maximum':int.from_bytes(hi,'little'),'flags':int.from_bytes(fl,'little')}
initial=working();assert initial['minimum']==204800 and initial['maximum']==33554432 and initial['flags']&4 and not initial['flags']&8
data=bytearray(50331648)
for i in range(0,len(data),4096):data[i]=65
memory=bytearray(80);memory[:4]=(80).to_bytes(4,'little');assert call(32,h,memory,80)['raw_return']==1
out={'schema':'g2-current-pre-resume-ws-child/1','initial':initial,'after_touch':working(),
     'touch_bytes':len(data),'peak_working':int.from_bytes(memory[8:16],'little'),'working':int.from_bytes(memory[16:24],'little'),
     'peak_commit':int.from_bytes(memory[64:72],'little'),'private':int.from_bytes(memory[72:80],'little'),
     'self_lift_attempts':0,'formal_admission_called':False}
print(json.dumps(out,separators=(',',':')),flush=True)
'''
ast.parse(CHILD)
D.mkdir()
def save(name,value):
    b=value if type(value) is bytes else (json.dumps(value,indent=2)+'\n').encode()
    need(len(b)<=262144,'ARTIFACT_BOUND')
    with (D/name).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def retain(reason,state):
    if not(D/'unknown.retained.json').exists():save('unknown.retained.json',{'reason':reason,'state':state})
    print('UNKNOWN_CURRENT_WS_CONTROL_RETAINED_NO_RETRY:'+reason,flush=True)
    while True:time.sleep(30)
api=Api()
for name,result,args in [('CreateFileW',H,[c.c_wchar_p,D,D,H,D,D,H]),
 ('GetFileInformationByHandleEx',I,[H,I,H,D]),('TerminateProcess',I,[H,D])]:
    fn=getattr(api.k,name);fn.restype=result;fn.argtypes=args
streams=[{'raw':bytearray(),'eof':False},{'raw':bytearray(),'eof':False}]
pins=[];first=[];state={};initialized=False;storage=None
result={'schema':'g2-current-pre-resume-ws-control/1','state':'UNKNOWN','source_definition_sha256':hashlib.sha256(raw).hexdigest(),
 'case_attempts':1,'new_jobs':0,'formal_native_starts':0,'original_V3_reruns':0,
 'source_target':'current protected private Py312 and current 55-op ABI; inherited tool Job unchanged',
 'minimum':MINIMUM,'maximum':MAXIMUM,'touch':TOUCH,'process_only_anti_relaxation':'NOT_ESTABLISHED',
 'working_set_vs_peak_tolerance':'OBSERVE_ONLY_NO_EXACT_RSS_UPPER_CLAIM'}
save('admission.json',{'new_child_max':1,'new_job_max':0,'native_work_calls':4096,'tail_calls':128,
 'source_bytes_cap':33554432,'hard_observation_seconds_after_create':15,'allocation_bytes':TOUCH,
 'working_set_maximum':MAXIMUM,'private_source_hash':'50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869',
 'formal_resource_approvals_unchanged':True,'scope':'pre-resume API integration control, independent count one'})
save('child.py.txt',CHILD.encode());save('slot',b'ONE_NEW_CURRENT_SOURCE_PRE_RESUME_CONTROL_NO_RETRY\n')
def meta(h):
    values=[]
    for kind,size in ((18,24),(1,24),(9,8)):
        b=c.create_string_buffer(size);api.good('GetFileInformationByHandleEx',h,kind,b,size,read=size);values.append(b.raw)
    ident,s,t=values
    return {'identity':f"{int.from_bytes(ident[:8],'little'):016x}"+ident[8:].hex(),'bytes':int.from_bytes(s[8:16],'little',signed=True),
            'links':int.from_bytes(s[16:20],'little'),'pending':bool(s[20]),'directory':bool(s[21]),'reparse':bool(int.from_bytes(t[:4],'little')&0x400)}
try:
    catalog=json.loads((R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3'/'held_rows.json').read_bytes())
    for row in catalog:
        h=api.own(api.good('CreateFileW',row['path'],0x80020080,1,None,3,0x00200000,None));pins.append(h)
        observed=meta(h);need(observed['identity']==row['identity'] and observed['bytes']==row['bytes'] and observed['links']>=1,'SOURCE_ID')
        need(not(observed['pending'] or observed['directory'] or observed['reparse']),'SOURCE_SHAPE')
        digest=hashlib.sha256();remaining=observed['bytes']
        while remaining:
            n=min(65536,remaining);b=c.create_string_buffer(n);got=D()
            api.good('ReadFile',h,b,n,c.byref(got),None,read=n);need(got.value==n,'SOURCE_SHORT_READ')
            digest.update(b.raw[:n]);remaining-=n
        b=c.create_string_buffer(1);got=D();api.good('ReadFile',h,b,1,c.byref(got),None,read=1);need(got.value==0 and digest.hexdigest()==row['sha256'],'SOURCE_HASH_EOF')
        first.append({'path':row['path'],**observed})
    rin,win=api.pipe(True);rout,wout=api.pipe();rerr,werr=api.pipe()
    inherited=(H*3)(rin,wout,werr);size=S()
    ok,error=api.call('InitializeProcThreadAttributeList',None,1,0,c.byref(size),read=8)
    need(not ok and error==122 and 0<size.value<=65536,'ATTRIBUTE_SIZE')
    storage=c.create_string_buffer(size.value);api.good('InitializeProcThreadAttributeList',storage,1,0,c.byref(size));initialized=True
    api.good('UpdateProcThreadAttribute',storage,0,0x20002,inherited,c.sizeof(inherited),None,None)
    startup,process=SIX(),PI();startup.base.cb,startup.base.flags=c.sizeof(SIX),0x100
    startup.base.stdin,startup.base.stdout,startup.base.stderr=rin,wout,werr;startup.attributes=c.cast(storage,H)
    argv=[PYTHON,'-I','-S','-B','-u','-X','utf8','-c',CHILD]
    command=c.create_unicode_buffer(subprocess.list2cmdline(argv));begin=time.monotonic_ns()
    api.good('CreateProcessW',PYTHON,command,None,None,True,0x08080004,None,str(R),c.byref(startup),c.byref(process))
    ph,th=api.own(process.process),api.own(process.thread);state.update(process=ph,thread=th)
    result['before_resume_identity']=api.identity(ph);result['before_resume_memory']=api.memory(ph)
    need(api.call('WaitForSingleObject',ph,0)[0]==258,'SUSPENDED_LIVE')
    result['before_working']=api.working(ph)
    api.good('SetProcessWorkingSetSizeEx',ph,MINIMUM,MAXIMUM,6)
    result['verified_pre_resume_limits']=api.working(ph)
    need(result['verified_pre_resume_limits']['minimum']==MINIMUM and result['verified_pre_resume_limits']['maximum']==MAXIMUM
         and result['verified_pre_resume_limits']['flags']&4 and not result['verified_pre_resume_limits']['flags']&8,'HARD_FLAG_READBACK')
    result['pre_resume_memory']=api.memory(ph)
    for h in (rin,win,wout,werr):api.close(h)
    resume=api.good('ResumeThread',th);need(resume==1,'EXACT_FIRST_RESUME');result['resume_previous_count']=resume;api.close(th)
    until=time.monotonic()+15;terminal=False
    while time.monotonic()<until:
        api.drain(rout,streams[0]);api.drain(rerr,streams[1])
        value,_=api.call('WaitForSingleObject',ph,50);need(value in (0,258),'WAIT_RESULT')
        if value==0:terminal=True;break
    need(terminal,'HARD_OBSERVATION_TIMEOUT')
    result['terminal_identity']=api.identity(ph,False);code=D();api.good('GetExitCodeProcess',ph,c.byref(code),read=4)
    result['exit']=code.value;result['terminal_memory']=api.memory(ph);result['terminal_limits']=api.working(ph)
    for _ in range(16):
        api.drain(rout,streams[0]);api.drain(rerr,streams[1])
        if all(v['eof'] for v in streams):break
    need(all(v['eof'] for v in streams),'EOF_COMPLETE');need(code.value==0 and not streams[1]['raw'],'CHILD_EXIT')
    result['child']=json.loads(bytes(streams[0]['raw']))
    need(result['child']['initial']==result['verified_pre_resume_limits'],'FIRST_CODE_SAME_LIMITS')
    need(result['terminal_identity']['created']==result['before_resume_identity']['created'] and int(result['terminal_identity']['exited'])>0,'ORIGINAL_TERMINAL')
    result['measured_to_terminal_and_EOF_ns']=time.monotonic_ns()-begin
    result['peak_excess_over_configured_max']=max(0,result['terminal_memory']['peak_working']-MAXIMUM)
    result['state']='PASS_SCOPED_PRE_RESUME_LIMIT_BINDING'
except BaseException as error:
    result['issue']={'type':type(error).__name__,'message':str(error)[:512]}
finally:
    api.cleanup=True;ph=state.get('process')
    if ph and api.call('WaitForSingleObject',ph,0)[0]!=0:
        api.good('TerminateProcess',ph,0xCC025503)
        if api.call('WaitForSingleObject',ph,5000)[0]!=0:retain('ORIGINAL_PROCESS_TERMINAL_UNKNOWN',result)
    if initialized:api.call('DeleteProcThreadAttributeList',storage)
    for label,stream in zip(('stdout','stderr'),streams):save(label+'.raw',bytes(stream['raw']))
    if result['state']=='PASS_SCOPED_PRE_RESUME_LIMIT_BINDING':
        finals=[meta(h) for h in pins]
        need(finals==[{k:v for k,v in row.items() if k!='path'} for row in first],'SOURCE_FINAL')
        save('sources.before_release.json',{'first':first,'final':finals,'original_terminal_and_EOF':True})
    for h in tuple(api.owned):
        try:api.close(h)
        except BaseException:retain('CLOSE_UNKNOWN_NO_RETRY',result)
    result.update(native_work_calls=api.work_calls,native_tail_calls=api.tail_calls,
      requested_bytes=sum(v['read_requested'] for v in api.events),events=api.events,owned_final=len(api.owned),
      stdout_eof=streams[0]['eof'],stderr_eof=streams[1]['eof'],source_first_final_count=len(first),
      candidate_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    save('actual.json',result)
print(json.dumps({'state':result['state'],'exit':result.get('exit'),'pre_resume':result.get('verified_pre_resume_limits'),
 'peak':result.get('terminal_memory'),'peak_excess':result.get('peak_excess_over_configured_max'),'owned_final':len(api.owned)}))
