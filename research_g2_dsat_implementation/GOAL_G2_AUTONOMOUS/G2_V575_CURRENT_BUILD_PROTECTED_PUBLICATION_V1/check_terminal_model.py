"""Source-backed return injection; no actual filesystem publication or Win32."""
import ast
from contextlib import nullcontext
from hashlib import sha256
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
path=HERE/'publish_frozen_v2.py';raw=path.read_bytes();tree=ast.parse(raw)
selected={'retain_if_unknown','exists','emit','publish','main'}
code=compile(ast.Module(body=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in selected],
                        type_ignores=[]),str(path),'exec')
class RetainedWait(BaseException):pass
class Budget:
    def __init__(self,case):self.case=case;self.retained=[];self.live_handles=0
    def charge(self,name,**kwargs):
        if self.case=='journal_close_charge' and name=='journal_close':raise RuntimeError('injected tail quota')
    def creation(self,*args):pass
    def hold(self):self.live_handles+=1
    def released(self):self.live_handles-=1
    def snapshot(self):return {'live_handles':self.live_handles}
class Journal:
    def __init__(self,case):self.case=case;self.closes=0
    def close(self):
        self.closes+=1
        if self.case=='journal_close_error':raise OSError('injected journal close')
class VirtualPath:
    def __init__(self,journal):self.journal=journal
    def exists(self):return False
    def open(self,*args,**kwargs):return self.journal
class API:
    def __init__(self,case):self.budget=Budget(case)
    def linked_ordinary_token(self):return nullcontext(object())
    def source_end_identity(self,*args):pass
    def wait(self,*args):return False
    def fingerprint(self,*args,**kwargs):return {'pid':30756}

def exercise(case):
    api=API(case);journal=Journal(case);reports=[];waits=[]
    entries=[{'role':str(i),'protected_target':f'D:/virtual/synthetic-{i}.bin',
              'frozen_source':{'path':str(i),'bytes':1,'sha256':'0'*64}} for i in range(5)]
    pub=types.SimpleNamespace(PYTHON=Path(sys.executable),HOST_PID=30756)
    pub.attached_console=lambda *args:(object(),{'pid':30756})
    pub.parents=lambda *args:[]
    pub.strict_absence=lambda *args:None
    pub.pin_source=lambda api,stack,row:(object(),{'identity':row['path']})
    pub.journal_event=lambda *args,**kwargs:None
    def fake_copy(api,source,original,record,target,descriptor,verify,event):
        event('CREATE_NEW_INTENT',str(target));event('CREATE_NEW_RETURNED',str(target))
        return {'identity':str(target),'bytes':1,'sha256':'0'*64}
    pub.change_one=fake_copy
    sdk=types.SimpleNamespace(OWNER_SID='S-1-5-21-FIXTURE')
    class Event:
        def wait(self):waits.append('retained');raise RetainedWait()
    def record(api,path,result):
        reports.append(dict(result))
        if case=='final_record_close':
            api.budget.live_handles=1;api.budget.retained.append(object())
            raise OSError('injected final record close')
        if case=='final_record_fsync':raise OSError('injected final fsync with confirmed close')
    def output(*args,**kwargs):
        if case=='broken_stdout':raise BrokenPipeError('injected stdout')
    def forced_readback(*args):
        api.budget.live_handles=1;api.budget.retained.append(object())
        raise OSError('injected context-close failure')
    namespace={'Path':Path,'json':json,'ExitStack':__import__('contextlib').ExitStack,
        'threading':types.SimpleNamespace(Event=Event),'print':output,'need':lambda value,label:None if value else (_ for _ in ()).throw(ValueError(label)),
        'sys':types.SimpleNamespace(argv=['model','--independent-readback' if case=='readback_close' else '--publish'],
                                    executable=sys.executable,flags=sys.flags,dont_write_bytecode=True),
        'publisher':lambda:pub,'api_for':lambda pub:(sdk,api),'rows':lambda pub:entries,'exact':lambda *args:b'',
        'record':record,'ordinary_preflight':lambda *args:0,'independent_readback':forced_readback,
        'JOURNAL':VirtualPath(journal),'OUTPUT':VirtualPath(journal),'READBACK':VirtualPath(journal)}
    exec(code,namespace)
    if case=='broken_stdout':
        api.budget.live_handles=1;api.budget.retained.append(object())
        invoked=lambda:namespace['retain_if_unknown'](api)
    else:invoked=namespace['main']
    status=None
    try:status=invoked()
    except RetainedWait:status='RETAINED_WAIT'
    if case in ('journal_close_error','journal_close_charge'):
        assert reports and reports[-1]['state']=='UNKNOWN_CUSTODY_NO_RETRY'
        assert status=='RETAINED_WAIT' and waits
        if case=='journal_close_charge':assert journal.closes==0
    elif case in ('final_record_close','broken_stdout','readback_close'):
        assert status=='RETAINED_WAIT' and waits
    elif case=='final_record_fsync':assert status==2 and not waits
    elif case=='normal':assert status==0 and reports[-1]['state']=='PASS_PUBLICATION_CURRENT_FIVE_ONLY'
    return {'case':case,'status':status,'record_states':[row['state'] for row in reports],
            'emergency_wait_entered':bool(waits),'journal_close_calls':journal.closes,
            'actual_protected_writes':0,'simulation_only':True}

cases=[exercise(case) for case in ('normal','journal_close_error','journal_close_charge','final_record_close',
                                 'final_record_fsync','broken_stdout','readback_close')]
result={'schema':'g2-v575-publication-terminal-return-injection/1','simulation_only':True,
        'source':{'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()},
        'cases':cases,'state':'PASS_SOURCE_BACKED_TERMINAL_MODEL','actual_protected_writes':0,'formal_native_starts':0}
with (HERE/'terminal_model.actual.json').open('x',encoding='utf-8',newline='\n') as out:
    json.dump(result,out,ensure_ascii=True,indent=2);out.write('\n')
print(json.dumps({'state':result['state'],'cases':len(cases),'actual_protected_writes':0}))
