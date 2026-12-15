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
previous=checked(ROOT/'G2_V1265_R47_OUTPUT_LAST_CALL_AND_CLOSE_V1'/'actual'/'files.actual.json','86dae51297d9e5b07a8db8e5df5f9bd86e545b51a3288222d356677a21a9bbb5')
failed=doc(previous)
baseline=doc(failed['intent'])
assert failed['anchor']==ledger and baseline['program']==program and baseline['source']==source
assert failed['ordinary_remaining']==failed['driver_main_starts']==failed['runner_starts']==failed['automatic_retries']==0
assert baseline['code']['sha256']=='9efeda27fb2b12375dc1be17aaa859936f3badb15437e11c5acb7e5d00cb7c82'
read(baseline['code']);read(baseline['scope'])
for label,row in failed['cases'].items():
    x=doc(row['before'])
    expected=label not in ('exact','cannot_open')
    assert x['live_after_driver']==expected and row['fixture_only_closes']==int(expected) and row['all_closed']
    if expected:
        assert x['close_marked'] and x['branch_line']==1129 and x['source_close_line']==1130
        assert x['unclosed_file']['size']==64 and read(row['after'])==read(failed['cases']['exact']['after'])
        assert [e['op'] for e in x['events']]==['open/create','write','flush','fsync']
staging=checked(ROOT/'G2_V1266_R47_PREOPEN_COST_AND_ORIGINAL_RETURNS_V1'/'staged_pair.json','e9cd55f2c3a537db769be300441c1595e7c6a9fc39e3c5e5ea1b9ad1c0f6b142')
pair=doc(staging)
assert pair['anchor']==ledger and pair['original_control']==previous and not pair['protected_publication']
candidate=pair['pairs']['driver']['local']
updated=pair['pairs']['supervisor']['local']
assert candidate['sha256'] in read(updated).decode() and digest(read(candidate))==candidate['sha256']
for k in ('patch','build_program','frozen_runner','previous_policy','previous_runtime','previous_execution_lock'):read(pair[k])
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

def table():
    rows={n.targets[0].id:n.value for n in ast.parse(read(candidate)).body if isinstance(n,ast.Assign)
          and isinstance(n.targets[0],ast.Name)}
    caps=ast.literal_eval(rows['EVIDENCE_CAPS'])
    choices=ast.literal_eval(rows['T20_IDS'])
    stages=ast.literal_eval(rows['T20_PHASES'])
    common=ast.literal_eval(rows['T20_PHASE_BASE_CAPS'])
    special=ast.literal_eval(rows['T20_RECOVERY_CAPS'])
    widths={}
    for v in choices.values():
        for name in stages:
            widths['T20_'+v+'_'+name+'.json']=special[v] if name=='RECOVERY' else common[name]
    widths['STATE_WITNESS.json']=caps['STATE_WITNESS.json']-sum(widths.values())
    for name in ('TEST_MANIFEST.json','SOURCE_LOCK.json','EARLY_FAILURE.json','RESOURCE_LEDGER.json','stdout.log','stderr.log','RESULTS.json'):
        widths[name]=caps[name]
    assert sum(widths.values())==933888 and len(widths)==16 and widths['STATE_WITNESS.json']>0
    return widths
def body_for(width):
    value=dict(scope='ORDINARY_SIZE_CONTROL_ONLY',test_evidence=False,padding='')
    def ser():return (json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii')
    if width==64:return document,wire
    value['padding']='x'*(width-len(ser()))
    raw=ser()
    assert len(raw)==width
    return value,raw
def batch(mod,label,native,events,files):
    root=folder/label
    root.mkdir()
    audit=mod.FaultSchedule(dict(native_api_calls=native,observation_events=events,model_api_calls=1,
        whole_process_rss_bytes=268435456,cumulative_native_payload_bytes=933888))
    audit.phase='EVIDENCE_OUTPUT'
    inputs=dict(output_root=root,output_claims=set(),output_charged={},native_handles=[])
    outcomes=[]
    for leaf,width in files.items():
        value,body=body_for(width)
        issue=None;returned=None
        try:returned=mod.emit_owned_evidence(inputs,audit,leaf,value)
        except AssertionError as exc:
            issue=str(exc)
            if issue not in ('EVIDENCE_FILE_NATIVE_RESERVE','EVIDENCE_FILE_OBSERVATION_RESERVE'):raise
        name=root/leaf
        file=None
        if issue is None:
            assert returned==digest(body) and name.read_bytes()==body and name.stat().st_nlink==1
            file=ref(name,body)
        else:assert not name.exists()
        outcomes.append(dict(leaf=leaf,bytes=width,file=file,issue=issue))
        if issue:break
    statuses=[]
    for obj in inputs['native_handles']:
        status=dict(path=obj['path'],closed=obj['stream'].closed,
            admission_started=obj['close_check_started'],invoked=obj['close_attempted'],returned=obj['close_returned'])
        statuses.append(status)
        assert all(status[k] is True for k in ('closed','admission_started','invoked','returned'))
    return dict(label=label,native_limit=native,event_limit=events,results=outcomes,
        spent=inputs['output_charged'],claimed=sorted(inputs['output_claims']),handles=statuses,
        events=audit.events,counts=audit.counts,peak=audit.rss_peak)
def main():
    assert sys.argv[1:]==['--local-output-only'] and (HERE/'outside.intent.json').is_file() and not folder.exists()
    anchor=ref(HERE/'outside.intent.json',(HERE/'outside.intent.json').read_bytes())
    plan=doc(anchor)
    assert plan['owner_pid']==os.getppid() and plan['staging']==staging and plan['formal_starts']==0
    assert plan['experiment']==ref(Path(__file__),Path(__file__).read_bytes())
    mod=extract(candidate)
    folder.mkdir()
    grid=[(i,j) for i in range(1,19) for j in range(1,7)]
    streams=[('both_exact',272,80),('last_api_short',271,80),('last_event_short',272,79)]
    slots=table()
    intent=save('intent.json',dict(grid=grid,streams=streams,slots=slots,outer=anchor,ordinary_attempts=1,automatic_retries=0))
    data=dict(schema='g2-v1267-ordinary-writer-boundaries/1',anchor=ledger,intent=intent,ordinary_pid=os.getpid(),
       state='UNKNOWN_NO_RETRY',cases={},driver_main_starts=0,supervisor_starts=0,runner_starts=0,
       formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,protected_writes=0,
       formal_28_54='NOT_RUN',automatic_retries=0,ordinary_remaining=0)
    try:
        for n,j in grid:
            name=f'n{n:02d}e{j:02d}'
            data['cases'][name]=batch(mod,name,n,j,{'stdout.log':64})
        for name,n,j in streams:data['cases'][name]=batch(mod,name,n,j,slots)
        assert len(data['cases'])==111
        data['state']='RECORDED_SINGLE_AND_CUMULATIVE_OUTPUT_BOUNDARIES'
    except BaseException as exc:
        data['issue']=dict(kind=type(exc).__name__,reason=str(exc)[:320],stack=chain(exc))
    receipt=save('boundary.actual.json',data)
    print(json.dumps(dict(receipt=receipt,state=data['state'],cases=len(data['cases']),issue=data.get('issue'))))
    return 2 if data.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())
