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
ledger=checked(ROOT/"G2_V1264_PARTIAL_LEDGER_V1.json","2b838f9613b3212db5e900c87a4b3be43cb00fc12efa3b3a1cd23d3a8d6077f9")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1264'
assert prior['acceptance']['sha256']=='88036955cd32c9c8f6dbd490f723f3ae65722a21a1eaf763869e1ee17ea29d5e'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
review=a['r47_V1200_R997_resource_decision_inputs']['review']
base=doc(review)
source=base['refs']['driver']
supervisor=base['refs']['R997']
program=doc(base['refs']['R812_width'])['input_refs']['executable']
assert source['sha256']=='a22408e1a22562dea7e5aafd373e41f6a49e5d0dc90dd035b42776ecf4a25760'
assert supervisor['sha256']=='e7a4d60304e613f710bceaf03a354f0384cf0533447e6621c607dd9fdeb4dd59'
assert program['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
original=read(source)
assert source['sha256'] in read(supervisor).decode()
assert all(x is None for x in base['approved'].values()) if 'approved' in base else not base['execution_authorized']
import time,sys,ctypes,hashlib
from types import SimpleNamespace as NS
assert Path(sys.executable)==Path(program['path']) and sys.version_info[:2]==(3,12)
assert sys.flags.no_site and sys.flags.isolated and sys.flags.utf8_mode and sys.dont_write_bytecode
read(program)
def extract(row):
    tree=ast.parse(read(row))
    selected={'FaultSchedule','emit_owned_evidence','close_owned_resources','assert_case_invariants'}
    constants={'EVIDENCE_BYTES','EVIDENCE_CAPS','T20_CASE','T20_PHASES','T20_IDS','T20_PHASE_BASE_CAPS','T20_RECOVERY_CAPS','T20_CAPS'}
    group=[n for n in tree.body if getattr(n,'name',None) in selected or
        isinstance(n,ast.Assign) and any(getattr(t,'id',None) in constants for t in n.targets)]
    assert len(group)==len(selected)+len(constants)
    env=dict(sys=sys,ctypes=ctypes,json=json,os=os,time=time,hashlib=hashlib)
    exec(compile(ast.Module(body=group,type_ignores=[]),row['path'],'exec',dont_inherit=True),env)
    close=next(n for n in group if getattr(n,'name',None)=='close_owned_resources')
    before_call=[n.lineno for n in ast.walk(close) if isinstance(n,ast.Call) and getattr(n.func,'attr',None) in ('event','check')]
    close_line,=[n.lineno for n in ast.walk(close) if isinstance(n,ast.Call) and getattr(n.func,'attr',None)=='close']
    assert max(before_call)<close_line
    return NS(**{k:env[k] for k in selected},allowed=before_call,line=close_line)
folder=HERE/'actual'
def save(name,data):
    v=encode(data)
    p=folder/name
    create(p,v)
    return ref(p,v)
def chain(exc):
    result=[]
    tb=exc.__traceback__
    while tb is not None:
        result.append(dict(site=tb.tb_frame.f_code.co_name,line=tb.tb_lineno))
        tb=tb.tb_next
    return result
document={'scope':'ORDINARY_COUNTER_TEST_ONLY','item':'fixed-test-data'}
wire=json.dumps(document,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()+b'\n'
def run_item(mod,label,native,slots):
    root=folder/label
    root.mkdir()
    name='stdout.log'
    audit=mod.FaultSchedule(dict(native_api_calls=native,model_api_calls=1,observation_events=slots,
        whole_process_rss_bytes=268435456,cumulative_native_payload_bytes=933888))
    audit.phase='EVIDENCE_OUTPUT'
    state=dict(output_root=root,output_claims=set(),output_charged={},native_handles=[])
    issue=None
    called=None
    try:called=mod.emit_owned_evidence(state,audit,name,document)
    except Exception as exc:issue=dict(kind=type(exc).__name__,reason=str(exc)[:120],sites=chain(exc))
    path=root/name
    handles=state['native_handles']
    assert len(handles)<=1
    opened=bool(handles)
    live=opened and not handles[0]['stream'].closed
    marker=opened and handles[0]['close_attempted']
    place=next((t['line'] for t in (issue or {}).get('sites',[]) if t['site']=='close_owned_resources'),None)
    observation=dict(case=label,limits=dict(native=native,events=slots),first_issue=issue,return_sha=called,
        claimed=sorted(state['output_claims']),charged=state['output_charged'],events=audit.events,counts=audit.counts,
        rss_peak=audit.rss_peak,opened=opened,close_marked=marker,live_after_driver=live,
        branch_line=place,source_close_line=mod.line,scope='Before any fixture cleanup')
    if live:
        stream=handles[0]['stream']
        st=os.fstat(stream.fileno())
        observation['unclosed_file']=dict(device=str(st.st_dev),index=str(st.st_ino),size=st.st_size)
        assert place in mod.allowed and place<mod.line
    seal=save(label+'.before_cleanup.json',observation)
    fixture_closes=0
    if live:
        # The exception was raised before FileIO.close, even when the old intent marker was already set.
        stream.close()
        fixture_closes+=1
        assert stream.closed
    content=None
    if path.exists():
        raw=path.read_bytes()
        assert raw==wire
        content=ref(path,raw)
        if live:
            st=path.stat()
            assert (str(st.st_dev),str(st.st_ino))==(observation['unclosed_file']['device'],observation['unclosed_file']['index'])
    assert all(v['stream'].closed for v in handles)
    return dict(before=seal,after=content,fixture_only_closes=fixture_closes,all_closed=True)

tests=[('exact',17,5),('one_native_short',16,5),('one_event_short',17,4),('preclose_query_short',14,5),('cannot_open',2,5)]
def main():
    assert sys.argv[1:]==['--one-ordinary-file-boundary'] and not folder.exists()
    evaluator=extract(source)
    folder.mkdir()
    intent=save('intent.json',dict(anchor=ledger,source=source,program=program,code=ref(Path(__file__),Path(__file__).read_bytes()),
       scope=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),cases=tests,attempts=1,automatic_retries=0,formal_R47_starts=0))
    result=dict(schema='g2-v1265-r812-final-file-remaining/1',intent=intent,anchor=ledger,ordinary_pid=os.getpid(),cases={},
       state='UNKNOWN_NO_RETRY',formal_28_54='NOT_RUN',formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
       protected_writes=0,automatic_retries=0,ordinary_remaining=0,driver_main_starts=0,runner_starts=0)
    try:
        for label,native,slots in tests:result['cases'][label]=run_item(evaluator,label,native,slots)
        result['state']='OBSERVED_R812_ORDINARY_FILE_RETURN_AND_REMAINING_HANDLES'
    except BaseException as exc:
        result['issue']=dict(kind=type(exc).__name__,detail=str(exc)[:240],trace=chain(exc))
    receipt=save('files.actual.json',result)
    print(json.dumps([receipt,result['state'],list(result['cases']),result.get('issue')]))
    return 2 if result.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())
