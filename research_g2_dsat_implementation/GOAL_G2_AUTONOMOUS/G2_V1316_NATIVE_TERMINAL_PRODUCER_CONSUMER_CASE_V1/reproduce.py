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
ledger=checked(ROOT/"G2_V1315_PARTIAL_LEDGER_V1.json","8f734d68e24f9fd22bb0f3001f22d70ad5769d47cb45986b594405b0126272e1")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1315'
assert prior['acceptance']['sha256']=='13c4e8b722e2104bc7e9bfe905898030217f758720f11f1ea2211123b357ea86'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
import threading
from contextlib import ExitStack
from types import SimpleNamespace as NS
from functools import wraps
from copy import deepcopy
scope=checked(ROOT/'G2_V1316_NATIVE_TERMINAL_PRODUCER_CONSUMER_CASE_V1'/'SCOPE.md','5470af73c4fe7b3f778453e0491cf15b5163d569e13d7570f0f006cb7444dfa3')
previous=a['native_V1150_current_console_draft_and_ordinary_source_window']
route_ref=previous['source_route']
assert route_ref['sha256']=='379adb44cf3688b642c511764d68be78c501f2e1097be97e033f7adb50caffa3'
route=doc(route_ref)
units=route['selected_components']
pair=a['native_V1291_to_V1298_management_ack_and_terminal_wait']['worktree']
base=doc(previous['unapproved_base'])
assert not base['dispatch_enabled'] and base['formal_approved_resources']==a['formal_approved_resources']
assert not route['formal_dispatch_allowed'] and len(base['runtime_sources'])==167
pins={'Observer':'00d2b12192f3180bd9784fcd48b07f986e4b0fa474f2681c690191e3dcd07790',
      'PositiveDriver':'0f301c8030bdd4d016d97abdbcaf33bfdb645887749d3f576339cf26ad10a9c6',
      'PositiveManager':'2fd57eb9daad900beb01853f53e9ca61d712fde8043d3b2f67f2a114a3ad95ef',
      'AuthorityTerminalStreamEvidence':'8740d1e144d13b6c7bdd4ae79649900931e10ec38b5f249481419937a4c4cd51',
      'AuthorityReceiptSeal':'5b73a8fdbda23657548c038a7c91e74d924bd585b53b2c222e1ba8e082f23599',
      'WindowsHostSDK':'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'}
for key,h in pins.items():
    assert units[key]['sha256']==h
    read(units[key])
published={k:units[k] for k in ('Observer','PositiveDriver','PositiveManager','LateManagerPlan')}
prior={**published,'PositiveManager':pair['manager']['local'],'LateManagerPlan':pair['binder']['local']}
assert prior['PositiveManager']['sha256']=='9ed50d1942d2fc61ca849930337364e5bfb12d3872613b6c01f715a820c51257'
assert prior['LateManagerPlan']['sha256']=='0a6be689347c119330fc152c07ebacf561835c5c2ecc09c53385bd98fd62d7cc'
for t in prior.values():read(t)
def node(src,name):
    return next(t for t in ast.parse(src).body if getattr(t,'name',None)==name)
def subset(info,names,env):
    src=read(info)
    nodes=[node(src,k) for k in names]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:env[k] for k in names})
def lib(info):
    env={'__name__':'_isolated_data_functions_','__file__':info['path']}
    exec(compile(read(info),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:x for k,x in env.items() if not k.startswith('__')})
proof_api=lib(units['AuthorityTerminalStreamEvidence'])
assert proof_api.ROLES==('observer','issuer','entry') and proof_api.LANES==('stdout','stderr')
sdk_tree=node(read(units['WindowsHostSDK']),'Win32')
def submethod(owner,k):return next(x for x in owner.body if getattr(x,'name',None)==k)
def result_fields(name):
    fn=submethod(sdk_tree,name)
    r,=[x for x in ast.walk(fn) if isinstance(x,ast.Return)]
    return [k.value for k in r.value.keys]
identity_fields=result_fields('identity')
assert identity_fields==['identity','bytes','directory']
terminal_fields=result_fields('terminal_fingerprint')
assert set(terminal_fields)=={'pid','created','exited','image','in_job','image_and_job_observed','same_original_handle'}
def wire(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
def fake_id(i):return f'{i:048x}'
# The only files in this model are bytearrays. No to-disk formal receipt or executable input.
class Handle:
    def __init__(self,leaf):
        self.name=leaf
        self.closed=False
        self.offset=0
    def close(self,tail=False):
        assert not self.closed
        self.closed=True
    def __enter__(self):
        assert not self.closed
        return self
    def __exit__(self,*exc):self.close()
class Memory:
    def __init__(self,root):
        self.root=root
        self.items={}
        self.calls=[]
        self.handles=[]
        self.budget=NS(cleanup=True,tail_until_ns=1000000,snapshot=lambda:dict(process_starts=1))
        self.sdk=NS(moment_ns=lambda:1,MAX_RECORD=8192)
        self.parent=Handle('.')
        self.descriptor_digest=digest(b'ORDINARY MODEL ONLY')
        self.directory=dict(path=str(root),identity=fake_id(1),descriptor_sha256=self.descriptor_digest,ordinary_maximum=0)
    def store(self,leaf,raw):
        assert leaf not in self.items
        self.items[leaf]=[fake_id(100+len(self.items)),bytearray(raw)]
        return self.ref(leaf)
    def ref(self,leaf):
        identity,raw=self.items[leaf]
        return dict(path=str(self.root/leaf),identity=identity,bytes=len(raw),sha256=digest(raw))
    def load(self,leaf):return json.loads(self.items[leaf][1])
    def replace_doc(self,leaf,obj):
        self.items[leaf][1]=bytearray((json.dumps(obj,ensure_ascii=True,indent=2)+'\n').encode('ascii'))
        return self.ref(leaf)
    def open(self,path,access,*,share,create=False,sddl=None):
        assert path.parent==self.root and share==1
        self.calls.append(('create' if create else 'open',path.name,0))
        if create:self.store(path.name,b'')
        assert path.name in self.items
        h=Handle(path.name)
        self.handles.append(h)
        return h
    def identity(self,h,path,*,directory=False,require_unique_link=True):
        assert not h.closed and require_unique_link
        if directory:
            assert path==self.root and h is self.parent
            name=self.directory['identity'];size=0
        else:
            assert path==self.root/h.name
            name,buf=self.items[h.name];size=len(buf)
        return dict(zip(identity_fields,[name,size,directory],strict=True))
    def source_end_identity(self,h,facts):
        assert facts==self.identity(h,self.root/h.name)
        self.calls.append(('final_id',h.name,0))
    def write(self,h,data,*,tail=False):
        assert not h.closed and 0<len(data)<=8192
        self.calls.append(('write',h.name,len(data)))
        self.items[h.name][1].extend(data)
    def flush(self,h):assert not h.closed
    def read(self,h,width):
        assert not h.closed and 0<width<=65536
        self.calls.append(('read',h.name,width))
        data=self.items[h.name][1][h.offset:h.offset+width]
        h.offset+=len(data)
        return bytes(data)
    def wait(self,h,n,tail=False):
        assert tail and not h.closed
        return True
    def terminal_fingerprint(self,h,birth):
        assert not h.closed and self.birth[h.name]==birth
        return self.originals['terminals'][h.name]['terminal'].copy()
    def exit_code(self,h):
        assert not h.closed
        return 0
    def descriptor(self,h):
        assert not h.closed
        return dict(protected=True,owner='S-1-5-32-544',raw=b'ORDINARY MODEL ONLY',sha256=self.descriptor_digest)
    def allowed_mask(self,descriptor,ordinary):
        assert descriptor==b'ORDINARY MODEL ONLY' and not ordinary.closed
        return 0
def context(api):
    return dict(json=json,sha256=sha256,Path=Path,threading=threading,api=api,
        DIRECTORY=api.root,PRIVATE='UNUSED',PRIVATE_SDDL='UNUSED')
def close_case(bundle,api,raws=None,edit=None):
    role_bodies={key:dict(pid=1100+n,created=10000+n,exited=0,image='MODEL_ONLY_'+key,in_job=False)
                  for n,key in enumerate(proof_api.ROLES)}
    terminals={key:dict(terminal=dict(**{**facts,'exited':21000-n},same_original_handle=True,
          image_and_job_observed='VERIFIED_LIVE_BEFORE_RESUME'),exit_code=0) for n,(key,facts) in enumerate(role_bodies.items())}
    assert all(set(z['terminal'])==set(terminal_fields) for z in terminals.values())
    api.birth=role_bodies
    api.originals=dict(state='ALL_ORIGINAL_TERMINALS_OBSERVED_HANDLES_HELD',terminals=terminals)
    obs=lib(bundle['Observer'])
    retention=obs.R7ObserverReservation(262144)
    env=dict(**context(api),observer=obs,observer_retention=retention)
    driver=subset(bundle['PositiveDriver'],['require','record','issuer_creation_observation','CandidateObserver','positive_observer_terminal'],env)
    mg=context(api)
    man=subset(bundle['PositiveManager'],['require','ManagerRetention','persist_manager_file','record','positive_child_receipt'],mg)
    mg['manager_retention']=man.ManagerRetention(1103406,524288)
    session=driver.CandidateObserver(api.sdk,api,driver.record,api.root,base['observer_source_records'],None,reservation=retention)
    session._reservation_baseline=0
    session._intent_checkpoint_completed=True
    session.issuer_birth=role_bodies['issuer'];session.entry_birth=role_bodies['entry']
    session.process=Handle('issuer');session.entry=Handle('entry')
    session.committed=True;session.created=True;session.resumed=True;session.start_issued=True
    # Scope ends at the final data interface. No role creation or authentication runs.
    session.recheck_sources=lambda:None
    if raws is None:raws=dict(entry_stdout=b'ENTRY\n',entry_stderr=b'',issuer_stderr=b'',observer_stdout=b'OBS\n',observer_stderr=b'',trace=b'')
    native=dict(model_only=True,state='LIVE_CONTROLLER_TERMINAL',closed=True,trace_exported=True,entry_resumes=1,
        entry_terminal=True,entry_exit=0,committed=True,post_commit_start_approved=True,commit_witness_write_issued=True,
        commit_witness_write_returned=True,commit_witness_written=211)
    for lane in proof_api.LANES:
        row=api.store('issuer.entry.'+lane+'.raw',raws['entry_'+lane])
        native.update({lane+'_eof':True,lane+'_file_id':row['identity'],lane+'_bytes':row['bytes'],lane+'_sha256':row['sha256']})
    trace=api.store('issuer.trace.prefix.bin',raws['trace'])
    assert trace['bytes']%56==0
    native.update(trace_file_id=trace['identity'],trace_prefix_rows=trace['bytes']//56,trace_sha256=trace['sha256'])
    def capture(body):return NS(raw=body,eof=True,issue=None,done=NS(wait=lambda s:True))
    session.captures=[capture(raws.get('issuer_prefix',b'')+wire(native)),capture(raws['issuer_stderr'])]
    sess=obs.LiveIssuerObservation.finalize.__wrapped__
    # Call the unchanged body, without a live-retention exception handler in the test harness.
    seal=sess(session,100)
    assert session.process.closed and session.entry.closed
    nested=api.load('closed_complete.json')
    if edit:
        edit(nested)
        seal=api.replace_doc('closed_complete.json',nested)
    result=dict(schema='g2-v649-positive-observer-originals/1',state='PASS_FORMAL_OBSERVER_ORIGINALS_ONLY',
      issuer_birth=session.issuer_birth,entry_birth=session.entry_birth,automatic_retries=0,model_only=True)
    result.update(driver.positive_observer_terminal(session,seal))
    ref=driver.record(api,api.root/'observer.result.json',result)
    report=dict(schema='g2-v651-positive-management-originals/1',state='PASS_POSITIVE_ORIGINALS_ONLY',
        observer_result=ref,automatic_retries=0,model_only=True)
    for key,birth in role_bodies.items():
        report.update({key+'_birth':birth,key+'_terminal':terminals[key]['terminal'],key+'_exit':0})
    report['formal_native_starts']=man.positive_child_receipt(report,result)
    for lane in proof_api.LANES:
        leaf='management.observer.'+lane+'.raw'
        body=raws['observer_'+lane]
        facts=man.persist_manager_file(api.root/leaf,body,report_identity=True)
        report[lane]=dict(path=str(api.root/leaf),identity=facts['identity'],bytes=len(body),sha256=digest(body),EOF=True)
    ref=man.record(api.root/'management.result.json',report)
    return ref,nested
def verify_case(api,ref,limits=None):
    if limits is None:limits={k+'_'+z:262144 for k in proof_api.ROLES for z in proof_api.LANES}
    begin=len(api.calls)
    with ExitStack() as holder:
        reader=proof_api.TerminalStreamEvidence(api.sdk,api,holder,api.ordinary if hasattr(api,'ordinary') else Handle('fixture_access'),
            api.parent,api.directory,limits,900000)
        try:
            accepted=reader.verify_once(api.originals,ref)
        except (ValueError,OSError) as error:
            issue=str(error)
            accepted=None
        else:
            issue=None
        again=None
        try:reader.verify_once(api.originals,ref)
        except ValueError as error:again=str(error)
        assert again=='TERMINAL_EVIDENCE_SPENT'
        held=len(reader.sources)
        assert all(not x[0].closed for x in reader.sources)
    trace=api.calls[begin:]
    assert all(x.closed for x in api.handles)
    return dict(issue=issue,verified_lanes=sum(len(lanes) for lanes in accepted['streams'].values()) if accepted else 0,
            held_verified=held,opens=[leaf for name,leaf,width in trace if name=='open'],
            raw_body_read_requests=sum(n for op,leaf,n in trace if op=='read' and leaf.endswith('.raw')),
            repeated_check=again)
def before_after(bundle,corrections=0):
    api=Memory(Path(r'D:\ORDINARY_MODEL_ONLY'))
    def change(seal):
        if corrections>=1:seal['state']='CLOSED_COMPLETE'
        if corrections>=2:seal['inner_stdout']['path']=str(api.root/'issuer.entry.stdout.raw')
        if corrections>=3:seal['inner_stderr']['path']=str(api.root/'issuer.entry.stderr.raw')
    ref,seal=close_case(bundle,api,edit=change if corrections else None)
    out=verify_case(api,ref)
    return dict(external_edits=corrections,seal_state=seal['state'],inner_fields={l:sorted(seal['inner_'+l]) for l in ('stdout','stderr')},
            checkpoint_width=len(api.items['closed_complete.json'][1]),**out)
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

def main():
    live=[before_after(published,i) for i in range(4)]
    pair_test=before_after(prior)
    assert pair_test==live[0]
    assert [x['issue'] for x in live]==['TERMINAL_EVIDENCE_CHECKPOINT_JOIN',
        'TERMINAL_EVIDENCE_REFERENCE:issuer.entry.stdout.raw','TERMINAL_EVIDENCE_REFERENCE:issuer.entry.stderr.raw',None]
    assert live[0]['seal_state']=='ORIGINALS_TERMINAL_STREAMS_COMPLETE'
    assert all('path' not in keys for keys in live[0]['inner_fields'].values())
    assert all(r['held_verified']==3 and not r['raw_body_read_requests'] and not r['verified_lanes'] for r in live[:3])
    assert live[3]['verified_lanes']==6 and live[3]['held_verified']==9
    record=dict(schema='g2-v1316-observer-seal-reference-conformance/1',anchor=ledger,scope=scope,
        program=ref(Path(__file__),Path(__file__).read_bytes()),route=route_ref,prior=prior,protected=published,
        verifier=units['AuthorityTerminalStreamEvidence'],sdk=units['WindowsHostSDK'],api_identity_keys=identity_fields,
        published_and_isolations=live,worktree_manager_alone=pair_test,state='REPRODUCED_STATE_AND_TWO_MISSING_PATHS',
        limits=['Data interface simulation. Creator inputs, role metadata, process results, ACLs and handles are models only.',
                'Zero formal starts. No dispatch or release decision is generated or inferred. Isolation cases are diagnostic edits on transient data only.',
                'Observed refusal concerns unchanged receipt composition if finalization is reached. It is not an observed formal path failure.'],
        formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,role_starts=0,protected_writes=0)
    seal('counterexample.json',record)
if __name__=='__main__':main()
