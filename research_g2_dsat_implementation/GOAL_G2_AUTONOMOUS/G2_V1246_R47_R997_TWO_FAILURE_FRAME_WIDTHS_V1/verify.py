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
ledger=checked(ROOT/"G2_V1245_PARTIAL_LEDGER_V1.json","e05689a4e6ac4012ff901ab2782bee8d6d245ea58e90421328ffdf20c165a80b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1245'
assert prior['acceptance']['sha256']=='cc7c1c152b6a84a4967ad5628983bef91cd86e0bd659b7d19539133e33635ef0'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
from types import SimpleNamespace as NS
if not __debug__:raise RuntimeError()
scope=a['r47_V1200_R997_resource_decision_inputs']['review']
cost=doc(scope)
protected=a['r47_V1086_protected_R997_same_attempt_ordinary_refusal']
timeout=a['r47_V998_R997_failure_frame_next_publication']
old=doc(timeout['local_live_cutoff'])
program=cost['refs']['R997']
source=read(program)
assert source==read(protected['protected_supervisor'])==read(old['local_supervisor'])
assert program['sha256']=='e7a4d60304e613f710bceaf03a354f0384cf0533447e6621c607dd9fdeb4dd59'
assert timeout['ordinary_timeout_controls_remaining']==0 and protected['ordinary_slots_remaining']==0
assert timeout['same_attempt_archive_disposition']=='UNKNOWN_NO_RETRY'
tree=ast.parse(source)
def find(nodes,key):
    item,=[n for n in nodes if getattr(n,'name',None)==key]
    return item
def constant(key):
    item,=[n for n in tree.body if isinstance(n,ast.Assign) and any(getattr(t,'id',None)==key for t in n.targets)]
    return ast.literal_eval(item.value)
def seq(node):return ast.get_source_segment(source.decode('utf-8'),node)
def env_of(nodes,env):
    exec(compile(ast.Module(body=nodes,type_ignores=[]),program['path'],'exec'),env)
    return env
cap=constant('FAILURE_STDOUT_CAP')
assert cap==1024
max_total=constant('EVIDENCE_BYTES')
child=constant('CHILD_ARTIFACT_CAP_SUM')
witness_max=max_total-child-cap
assert witness_max==1162240
current=cost['candidate_numbers']['R7']['supervisor_witness_bytes']
assert current==524288
variants=constant('T20_TERMINAL_TAGS')
phases=constant('T20_TERMINAL_PHASES')
names=['STATE_WITNESS.json']+[f'T20_{tag}_{part}.json' for tag in variants for part in phases]
assert len(set(names))==len(names)==9
raw=source.decode('utf8')
for token in ('DWORD = ctypes.c_uint32','LARGE_INTEGER = ctypes.c_int64','0 <= facts.st_dev < 1 << 64',
    '0 < facts.st_ino < 1 << 128','self.charged + len(data) <= cap','self.charged += len(data)',
    'self.io.uncertain_serialized += len(data)','policy["_policy_sha256"] = hashlib.sha256(raw).hexdigest()',
    'self.leaf, self.identity, self.close_issued = path.name, None, False',
    '0 <= info.st_dev < (1 << 64) and 0 <= info.st_ino < (1 << 128)',
    'CHILD_ARTIFACT_CAP_SUM + evidence["witness_bytes"] + failure_stdout <= EVIDENCE_BYTES',
    'item.dwHighDateTime << 32','outer_frequency == frequency.value'):
    assert token in raw,token
assert raw.count('self.io.uncertain_serialized +=')==1 and raw.count('meter.open_file(')==1
assert raw.count('read_t20_terminal_evidence(')==2 and raw.count('t20_readback_file(')==3
assert raw.count('output.emit_failure_stdout(')==1
top=find(tree.body,'main')
assert seq(top).index('return 1')<seq(top).index('return supervise(')
types=[find(tree.body,n) for n in ('AdmissionError','require','canonical','preflight_refusal_frame')]
# Use only the in-memory encoder. Neither main, process launch nor the real output method is called.
env=env_of(types,dict(json=json,FAILURE_STDOUT_CAP=cap,os=NS(getpid=lambda:(1<<32)-1)))
canonical=env['canonical']
pre=env['preflight_refusal_frame']
err=env['AdmissionError']
out=find(find(tree.body,'OutputController').body,'emit_failure_stdout')
record,=[n.value for n in out.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='record']
assert isinstance(record,ast.Dict) and 'frame = canonical(record) + b"\\n"' in seq(out)
fields=compile(ast.Expression(record),program['path'],'eval')
custody=find(find(tree.body,'T20ReadbackBudget').body,'custody')
get=env_of([custody],{})['custody']
max32=(1<<32)-1
max64=(1<<64)-1
max127=(1<<127)-1
max128=(1<<128)-1
identity=dict(device=str(max64),file_index=str(max128))
def preflight(counter,issue):
    counts=dict(QueryPerformanceFrequency=counter,QueryPerformanceCounter=counter)
    row={k:counter for k in ('attempts','read_requested','read_returned','files_opened','refusals')}
    io=NS(totals={'PRE_QPC_COST':row},rows={'PRE_QPC_COST/source.close':{'successes':counter}})
    return pre(err(issue),2**63-1,2**63-1,NS(counts=counts),NS(supervision_begin=2**63-1),NS(io=io))
def failure(bound,leaf,known=True,closing=False,child=0,supervisor=True):
    reader=None
    if leaf is not None:
        inst=NS(live=leaf!='',leaf=leaf,identity=identity if known else None,close_issued=closing,close_returns=9)
        reader=NS(custody=lambda:get(inst))
    local=NS(policy={'_policy_sha256':'f'*64},witness_object=identity,
        witness_prefix=dict(sequence=bound,bytes=bound,sha256='f'*64),charged=bound,
        io=NS(uncertain_serialized=bound),file_close_returned=False,eof=dict(stdout=False,stderr=False))
    args=dict(self=local,child=NS(pid=None if child==2 else max32,exited=False,creation_time='UNKNOWN' if child==1 else max64),
        t20_meter=reader,final_committed=False,observer=NS(parent_pid=max32,parent_creation=max64) if supervisor else None)
    return canonical(eval(fields,dict(os=env['os']),args))+b'\n'
shape={}
for title,limit in [('V1200_candidate',current),('joint_file_maximum',witness_max)]:
    widths={}
    for name in [None,'',*names]:
        w=[len(failure(limit,name,identified,closing,mode,parent)) for identified in (False,True)
           for closing in (False,True) for mode in (0,1,2) for parent in (False,True)]
        widths['no_budget' if name is None else name or 'no_live_original']=max(w)
    longest=max(widths.values())
    example=failure(limit,'T20_V01_RECOVERY.json')
    assert len(example)==longest
    shape[title]=dict(maximum_witness_bytes=limit,widths=widths,upper=longest,
        rows=len(widths)*len(w),margin=cap-longest,max_shape_sha256=digest(example))
assert [v['upper'] for v in shape.values()]==[861,865]
frame=preflight(max127,'Z'*64)
assert len(frame)==771 and json.loads(frame)['issue']=='Z'*64
assert json.loads(preflight(0,'Z'*65))['issue']=='PREFLIGHT_ADMISSION_REFUSED'
try:preflight(1<<127,'X')
except err as exc:assert str(exc)=='PREFLIGHT_RECEIPT_COUNTER_RANGE'
else:raise AssertionError('accepted invalid count')
anchors={}
for label,streams in [('before_supervision',protected['raw_streams']),('during_supervision',old['supervisor_raw_stream_refs'])]:
    blob=read(streams['stdout'])
    assert not read(streams['stderr']) and blob.count(b'\n')==1
    archived=json.loads(blob)
    assert canonical(archived)+b'\n'==blob
    if label=='before_supervision':
        assert set(archived)==set(json.loads(frame)) and len(blob)==408
        env['os'].getpid=lambda:archived['pid']
        copies=archived['explicit_io']
        original_count=NS(totals={'PRE_QPC_COST':copies},rows={'PRE_QPC_COST/source.close':{'successes':copies['close_returns']}})
        exact=pre(err(archived['issue']),int(archived['outer_start']),int(archived['frequency_hz']),NS(counts=archived['clock_calls']),
                   NS(supervision_begin=int(archived['preflight_begin'])),NS(io=original_count))
        assert exact==blob
    else:
        assert set(archived)==set(json.loads(example)) and len(blob)==628 and archived['t20_reader'] is None
        f=archived
        actual_obj=NS(policy={'_policy_sha256':f['policy_sha256']},witness_object=f['witness_object'],witness_prefix=f['prefix'],
              charged=f['witness_charged'],io=NS(uncertain_serialized=f['witness_uncertain']),file_close_returned=f['witness_close_returned'],
              eof=f['child_stdio_eof'])
        args=dict(self=actual_obj,child=NS(pid=f['child_pid'],exited=f['child_terminal'],creation_time=f['child_created']),
              t20_meter=None,final_committed=f['final_witness_committed'],observer=NS(parent_pid=f['supervisor_pid'],parent_creation=f['supervisor_created']))
        assert canonical(eval(fields,{},args))+b'\n'==blob
    anchors[label]=dict(streams=streams,bytes=len(blob),reencoded_exactly=True)
upper=max(len(frame),shape['joint_file_maximum']['upper'])
assert upper==865 and upper<=cap
summary=dict(schema='g2-v1246-r997-standalone-stdout-two-branches/1',state='TWO_FIXED_STDOUT_RECORD_SHAPES_BOUNDED_ONLY',
    anchor=ledger,source=program,old_sizing=scope,old_timeout=timeout['local_live_cutoff'],historical_examples=anchors,
    preflight=dict(upper=len(frame),margin=cap-len(frame),max_shape_sha256=digest(frame),counter_fields=8,
                   max_unsigned_counter_digits=39,issue_ASCII_max=64,pid_digits=10,clock_digits=19),
    terminal=shape,t20_file_names=names,exclusive_upper=upper,stdout_slot=cap,minimum_margin=cap-upper,
    evidence_bound_input_for_review={'supervisor_failure_stdout_upper':upper},existing_reserved_bytes_preserved=True,
    arithmetic=[
       'For preflight refusal, eight nonnegative counters below 2^127 use at most 39 digits each. The label is restricted to 64 safe ASCII characters. Clock values are positive signed 64-bit decimals or null. A Windows DWORD PID takes at most ten digits.',
       'In the supervision branch, a checked SHA-256 occupies 64 hex characters, PID uses ten digits, FILETIME uses twenty, volume and file index use twenty and thirty-nine digits. Null, UNKNOWN and missing owner variants are shorter.',
       'The cumulative witness charge bounds the accepted prefix length and number of positive-length records. Failed uncertain bytes are added at most once per charged record. The 2097152-byte aggregate less 933888 and 1024 limits witness size to 1162240. All four numeric maxima may be overcounted together.',
       'One fixed STATE_WITNESS plus two variants times four frozen phase names. At most nine original close returns. Live with the longest name, complete identity and false close flag dominates null and closed forms.',
       'The preflight refusal handler returns before supervision. During supervision at most one failure frame is issued. Both encoders append one LF and use binary stdout. The two widths combine by maximum.'],
    scope=['Source-based reservation for the two explicit stdout frames only. Extremal values need not be jointly reachable. Neither delivery nor a persisted full failure trace follows.',
      'Excludes unhandled errors, stderr, mixed output, storage failure, witness failure suffix, complete Driver traceback, pre-Python failures and all outer archives.',
      'The mandatory slot is still 1024. The margin is not transferred to another cost. No certificate, approval or new timeout attempt.'],
    old_timeout_disposition=timeout['same_attempt_archive_disposition'],formal_dispatch_allowed=False,formal_native_starts=0,
    formal_native_remaining=1,formal_R47_starts=0,formal_R56='NOT_RUN',formal_approved_resources=a['formal_approved_resources'],
    new_role_starts=0,actual_formal_overrun='UNKNOWN',protected_writes=0)
target=HERE/'standalone_widths.json'
body=encode(summary)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),upper,cap-upper]))
