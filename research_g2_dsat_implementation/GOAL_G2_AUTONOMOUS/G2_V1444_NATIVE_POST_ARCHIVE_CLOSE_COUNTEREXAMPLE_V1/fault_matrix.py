from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1443_PARTIAL_LEDGER_V1.json","f184c12cdcbb7f30893c60e98865643751e30d87f5720443e4fff37250d91396")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1443'
assert prior['acceptance']['sha256']=='9cb6374ced193b0dbf46fce9d902e6665c15cc3159258cf3826d5e6fe90b7ef7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]

def acc(match):
    v,=[v for k,v in a.items() if match in k]
    return v
order=acc('native_V1342')
content=acc('native_V1347')
fields=acc('native_V1351')
requests=acc('native_V1362')
pairs=acc('native_V1363')

z=doc(order['installed_floor'])
decision=doc(z['decision'])
request=doc(z['request'])
plan=doc(z['policy'])
comparison=doc(z['comparison'])

vx=doc(doc(doc(comparison['reference'])['reference'])['baseline'])
build=doc(a['native_issuer_trace_guard_successor']['native_same_build'])
srcs=vx['sources'] if type(vx['sources'])is list else list(vx['sources'].values())
keeperref,=[y for y in srcs if y['path'].endswith('.h')]
kh=read(keeperref).decode()

snap={str(Path(it['candidate']['path']).relative_to(d(971)/'CANDIDATE')).replace(chr(92),'/'):it['candidate']for it in build['staged_sources']}
def native(k):return read(snap[k]).decode()
slots=doc(srcs[4])['conditional_current_build_account']['existing_native_fixed_slots']

p=read(z['installed']['P']).decode()
block=acc('native_V1367')
sync=doc(block['independent'])

reference=doc(block['input_data'])
assert sync['fixture']==block['input_data'] and reference['reader']==z['installed']['P']
run6=doc(requests['source'])
normal=doc(pairs['normal'])
causal=doc(pairs['causal'])
assert pairs['base']==causal['without_extra_positive_reads'] and pairs['ordered_upper']==causal['causal_upper']
assert normal['P14']==causal['P14']==z['installed']['P']
assert run6['manager']==z['installed']['Manager'] and run6['binder']==z['installed']['Binder']
assert run6['selected']['installed_manager_with_ack']==z['manager']['mandatory']+1==1089537
assert run6['selected']['ceiling']==order['contract']['global_limit']==2097152
assert decision['CC01_USER_DECISION']=='APPROVE' and decision['original_lossless_obligations_preserved']
def extract(vector):
    whole=read(vector['data'])
    result={}
    pos=0
    for k,d in vector['slots'].items():
        assert pos==d['offset']
        result[k]=whole[pos:pos+d['bytes']]
        pos+=d['bytes']
        assert digest(result[k])==d['sha256']
    assert pos==len(whole)
    return result

m21=checked(d(1421)/'paired.json','87ce060e6b80465379d5cdcddfeb83460d5a0f839a1fd7be10f25ae87afd7f6e')
paired=doc(m21)
assert paired["anchor"]["sha256"]=="918ea82ca61d1e296a5adab61458eae06054b4779ea7eb53c0f3d17e53986655" and paired['inputs']==block['input_data']
gg=paired['groups']

m22=checked(d(1422)/'frontier.json','f31b677e54a99e71f2f2f102b6e8cccdf402b3f420e85327c0dd2d8197812018')
frontier=doc(m22)
obsref=acc('native_V1306')['independent']
ob=doc(obsref)
price1352=doc(fields['independent'])

current=doc(acc("native_V1422")['other'])
producer=read(z['installed']['Manager']).decode()
binder=read(z['installed']['Binder']).decode()
observer=read(z['installed']['Observer']).decode()
driver=read(plan['driver']).decode()
model=doc(fields['envelope'])
cand=doc(order['candidate'])

m0=cand['components']['PositiveManager']
b0=cand['components']['LateManagerPlan']
mp=read(m0['local']).decode()
bp=read(b0['local']).decode()
vp=read(model['program']).decode()

sdkref=model['sources']['WindowsHostSDK']
sdktext=read(sdkref).decode()
assert model['sources']['PositiveManager']==m0['previous']==z['installed']['Manager']
assert model['sources']['LateManagerPlan']==b0['previous']==z['installed']['Binder']

# Only the terminal slice of the manager and the file/handle accounting methods.
# No role entry, source loading, OS process, credential or native API invocation.
from types import SimpleNamespace as NS
from copy import deepcopy
import threading
class FrozenCustody(BaseException):pass
class TimedOut(BaseException):pass
def chosen(tree,keys):
    return [pick(tree,k)for k in keys.split()]
def no_native(tree,cls,keys):
    v=deepcopy(pick(tree,cls))
    v.body=chosen(v,keys)
    v.bases=[]
    return v
def definitions(text):
    doc=ast.parse(text)
    src=pick(doc,'run_positive_manager')
    maintry,=[row for row in src.body if isinstance(row,ast.Try)and len(row.body)>10]
    off,=[idx for idx,row in enumerate(maintry.body)if isinstance(row,ast.For)and
          ast.unparse(row.target)=='(name, capture)'and 'persist_manager_file' in ast.unparse(row)]
    assert "recheck_runtime_sources(" in ast.unparse(maintry.body[off-1])
    suffix=deepcopy(src.body[src.body.index(maintry):])
    suffix[0].body=suffix[0].body[off:]
    alias=ast.parse('def check(state):\n    pass').body[0]
    args=('p','issuer','entry','control_guard','pipes','held','captures','overlapped_captures','result',
          'directory_created','created','resumed','terminal','owned_tree_adopted','thread','launch_copies','birth')
    alias.body=ast.parse('\n'.join(key+'=state.'+key for key in args)).body
    alias.body+=[pick(src,'retain_with_streams')]+suffix
    mgr=chosen(doc,'require ManagerRetention persist_manager_file record retained_report close_manager_pipes archive_manager_failure_lanes')
    if any(getattr(x,'name',None)=='OrderedManagerRetention'for x in doc.body):
        mgr+=chosen(doc,'OrderedManagerRetention')
    sdk=ast.parse(sdktext)
    methods=chosen(sdk,'HostRefusal HostUnknown need OwnedHandle')
    methods.append(no_native(sdk,'Win32','wait'))
    module=ast.fix_missing_locations(ast.Module(ast.parse('from __future__ import annotations').body+methods+mgr+[alias],type_ignores=[]))
    # Verify the selected slice contains no native import or role activation.
    assert not any(isinstance(v,ast.Import)for v in ast.walk(module))
    return compile(module,'<conditional terminal branch>','exec'),digest(ast.dump(alias).encode())
class MemoryPath:
    def __init__(self,n,base=None):self.name=n;self.parent=base
    def __truediv__(self,n):return MemoryPath(n,self)
    def __str__(self):return 'memory/'+self.name
    def exists(self):return True
    def is_file(self):
        assert self.name=='observer.result.json'
        return True

class Fault(Exception):pass
class File:
    def __init__(self,record,owner):self.record,self.owner=record,owner
    def __enter__(self):return self
    def __exit__(self,*details):
        self.owner.fail('file_close:'+self.record['leaf'])
        self.record['closed']=True
class Budget:
    def __init__(self,lab):
        self.lab=lab
        self.live_handles=0
        self.retained=[]
        self.cleanup=True
        self.charges=[]
    def hold(self):self.live_handles+=1
    def released(self):
        self.live_handles-=1
        self.lab.fail('account:'+self.lab.latest)
    def charge(self,key,**kw):
        self.charges.append(key)
        self.lab.fail('charge:'+key)
    def snapshot(self):
        return dict(calls=len(self.charges),live_handles=self.live_handles)
class Lab:
    def __init__(self,executable,errors=(),ordered=False,widths=(11,9)):
        self.errors=list(errors)
        self.failures=[]
        self.wait_targets=[]
        self.opens=[]
        self.closing=[]
        self.records={}
        self.reports=[]
        self.latest=None
        self.budget=Budget(self)
        self.directory=MemoryPath('memory')
        lab=self
        class Event:
            def wait(self):raise FrozenCustody('MEMORY_ONLY')
        class Thread:
            ident=42
            def join(self,timeout):pass
            def is_alive(self):return False
        def notice(line,flush):
            assert flush
            self.reports.append(json.loads(line))
        self.env=dict(DIRECTORY=self.directory,PRIVATE=None,threading=NS(Lock=threading.Lock,Event=Event),
             json=json,api=self,sdk=NS(moment_ns=lambda:7),print=notice,sha256=sha256,INVALID_HANDLE=-1,WAIT_TIMEOUT=258,
             remaining_seconds=lambda *args,**kwargs:1,ORDERED_TERMINAL_CAP=524288,POST_RESULT_UNKNOWN_CAP=269)
        exec(executable,self.env)
        self.env['manager_retention']=self.env['OrderedManagerRetention'if ordered else 'ManagerRetention'](1089536,524288)
        self.byval={}
        def take(label):
            v=len(self.byval)+10
            self.byval[v]=label
            return self.env['OwnedHandle'](self,v,label)
        guards=[take('source_A'),take('source_B')]
        def close_sources():
            for h in reversed(guards):h.close(tail=True)
        self.sources=guards
        signals=NS(wait=lambda _t:True,is_set=lambda:True)
        self.expected=[b'A'*widths[0],b'B'*widths[1]]
        pipes=[take('pipe_read'),take('pipe_write')]
        caps=[NS(handle=h,done=signals,thread=Thread(),eof=True,raw=r,issue=None,cap=w)
            for h,r,w in zip(pipes,self.expected,(32768,8192))]
        adapters=[NS(pending=None,pipe=h,first_cutoff=None,late_error=None)for h in pipes]
        self.state=NS(p=take('observer'),issuer=take('issuer'),entry=take('entry'),control_guard=take('guard'),
             pipes=pipes,held=NS(close=close_sources),captures=caps,overlapped_captures=adapters,
             result={'state':'UNKNOWN_NO_RETRY','formal_native_starts':0,'observer_terminal':{'simulated':True},
                'observer_exit':0,'entry_exit':0,'issuer_exit':0,'automatic_retries':0},
             directory_created=True,created=True,resumed=True,terminal=True,owned_tree_adopted=True,
             thread=None,launch_copies=[],birth={})
        if 'residual' in errors:self.budget.live_handles+=1
        if 'pending' in errors:adapters[0].pending=object()
    def fail(self,point):
        if self.errors and self.errors[0]==point:
            self.errors.pop(0)
            self.failures.append(point)
            raise Fault(point)
    def CloseHandle(self,h):
        name=self.byval[h]
        self.closing.append(name)
        self.latest=name
        if self.errors and self.errors[0]=='unknown:'+name:
            self.failures.append(self.errors.pop(0))
            return 0
        self.fail('closing:'+name)
        return 1
    def wait(self,h,t,tail):
        self.wait_targets.append('none'if h is None else 'closed' if h.closed else 'uncertain' if h in self.budget.retained else 'live_handle')
        return self.env['Win32'].wait(self,h,t,tail=tail)
    def WaitForSingleObject(self,h,ms):
        assert h==self.state.p.value and ms==0
        self.fail('wait')
        return 0
    def file_bytes(self,path,cap):
        self.fail('read_after_failure')
        return {},b'{"state":"PASS_FORMAL_OBSERVER_ORIGINALS_ONLY"}'
    def open(self,path,mode,**opts):
        leaf=path.name
        self.opens.append(leaf)
        assert leaf not in self.records and opts['create']
        self.fail('open:'+leaf)
        item=dict(leaf=leaf,body=b'',flushed=False,closed=False)
        self.records[leaf]=item
        return File(item,self)
    def identity(self,h,path):return dict(identity='0'*48,bytes=0)
    def write(self,h,raw):
        self.fail('write:'+h.record['leaf'])
        h.record['body']+=raw
    def flush(self,h):
        self.fail('sync:'+h.record['leaf'])
        h.record['flushed']=True
    def run(self):
        err=None
        try:
            r=self.env['check'](self.state)
            outcome='RETURN_'+str(r)
        except FrozenCustody:outcome='PARK_REQUESTED'
        except Exception as e:
            outcome='ESCAPED'
            err=[type(e).__name__,str(e)[:110]]
        names=['management.observer.stdout.raw','management.observer.stderr.raw']
        confirmed=[]
        for lane,name,body in zip(('stdout','stderr'),names,self.expected):
            item=self.records.get(name)
            proof=self.state.result.get(lane)
            ok=bool(item and item['flushed'] and item['closed'] and item['body']==body and proof and
                proof['EOF'] and proof['bytes']==len(body)and proof['sha256']==digest(body))
            confirmed.append(ok)
        r=self.records.get('management.unknown.json')
        saved=json.loads(r['body']) if r and r['body']and r['closed']and r['flushed']else None
        return dict(outcome=outcome,escaped=err,events=self.failures,waits=self.wait_targets,closes=self.closing,
            charged_waits=self.budget.charges.count('WaitForSingleObject'),confirmed=confirmed,opens=self.opens,
            files={k:dict(bytes=len(i['body']),sha256=digest(i['body']),closed=i['closed'],sync=i['flushed'])for k,i in self.records.items()},
            retained=[h.name for h in self.budget.retained],remaining=self.budget.live_handles,
            unknown=saved,announcements=self.reports,issue=self.state.result.get('issue'),
            approved_credits=0)

STEPS={'issuer':'issuer','entry':'entry','observer':'observer','pipe_write':'pipes','pipe_read':'pipes','source_B':'sources','source_A':'sources'}
post={key+leaf:stage for key in ('unknown:','closing:','charge:CloseHandle:','account:')for leaf,stage in STEPS.items()}
post.update(pending='pipes',residual='balance')
others=['normal','sync:management.observer.stdout.raw','sync:management.observer.stderr.raw','sync:management.result.json','unknown:guard']
def grid(code,ordered=False):
    return {name:Lab(code,[]if name=='normal'else[name],ordered,widths=(32768,8192)).run()for name in (*post,*others)}

statement=checked(HERE/'SEPARATION.md','1db2f3646556f4acb2175b65fac397f89af52c9940eb85d66299c229bf00a1fe')

assert not any([cand['formal_dispatch_allowed'],cand['protected_published'],plan['dispatch_enabled']])
live,signature=definitions(producer)
candidate,candidate_signature=definitions(mp)
assert signature==candidate_signature and len(post)==30
rows=grid(live)
other=grid(candidate,True)
for name in rows:
    for key in ('outcome','escaped','waits','charged_waits','confirmed','closes','events','issue'):
        assert rows[name][key]==other[name][key]
for name,stage in post.items():
    rec=rows[name]
    assert rec['charged_waits']==1 and len(rec['waits'])==1 and rec['confirmed']==[True,True]
    if stage in ('pipes','sources','balance'):
        assert rec['waits']==['none']and rec['outcome']=='ESCAPED' and rec['escaped'][0]=='AttributeError'
        assert rec['unknown'] is None and not rec['announcements']
assert rows['unknown:observer']['waits']==['uncertain']
assert rows['account:observer']['waits']==['closed']
assert rows['normal']['outcome']=='RETURN_0' and not rows['normal']['remaining']
assert all(rows[k]['outcome']=='PARK_REQUESTED' for k in others[1:])
assert sum(rows[k]['outcome']=='ESCAPED'for k in post)==18
result=dict(schema='g2-v1444-data-only-release-control/1',state='CLEANUP_SECONDARY_WAIT_ON_ABSENT_OR_UNCERTAIN_OBSERVER',
   anchor=ledger,statement=statement,program=make(Path(__file__)),installed=m0['previous'],worktree=m0['local'],source_sdk=sdkref,
   same_terminal_body=signature,used_in_memory_only=True,post=post,controls=others,all_positions=rows,
   comparison_sources=[m0['previous'],m0['local']],post_cases=len(post),escaped=18,waits_after_release=len(post),
   null_waits=18,uncertain_waits=1,closed_waits=1,formal_native_starts=0,formal_native_remaining=1,
   formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],role_starts=0,
   protected_writes=0,automatic_retries=0,limits=['Exact AST suffix and two close/wait methods with memory-only files and artificial outcomes. No live process status was queried. The null case charges a wait but does not reach a native wait.',
    'Fault positions are different modeled calls, not Windows frequency estimates. The source-holder mock stops at first error. A real context stack can invoke other callbacks while unwinding.',
    'Two capture payloads 32768 and 8192 use placeholder bytes. Retained notices and park requests are observed in memory only. No production credit.'])
create(HERE/'baseline.json',encode(result))
print(make(HERE/'baseline.json'),len(rows),result['escaped'])
