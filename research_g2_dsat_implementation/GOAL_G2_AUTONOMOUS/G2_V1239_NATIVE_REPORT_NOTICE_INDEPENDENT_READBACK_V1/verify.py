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
ledger=checked(ROOT/"G2_V1234_PARTIAL_LEDGER_V1.json","18be852ac10816f5fec1aecedf17a974d9a296304ec3ca457056d613b01d28ca")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1234'
assert prior['acceptance']['sha256']=='d86244b04ddbce8bc4872870d191566f5de0e492f1868dd3324a7fe0da9e3ac4'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}
evidence=checked(ROOT/'G2_V1236_NATIVE_ASYMMETRIC_INDEPENDENT_AUDIT_V1'/'asymmetric.actual.json','621c572c31f646bc2e3515d498839f60c7828c451acf81dc82da410e98e8e731')
audit=doc(evidence)
assert audit['anchor']==ledger and audit['ordinary_attempts_remaining']==0
for x in audit['inventory'].values():read(x)
source=audit['program']
assert source==a['native_V1193_to_V1195_quiet_and_full_fragment']['worktree']
assert not a['native_V1193_to_V1195_quiet_and_full_fragment']['worktree_published']
read(audit['unchanged_published'])

binding=checked(ROOT/'G2_V1237_NATIVE_REPORT_RETURN_WORKTREE_V1'/'notice.binding.json','baf7152ec4810f40e6416987fc45f87780dccfebdfb031e904f03530357fd678')
study=doc(binding)
assert study['anchor']==ledger and study['evidence']==evidence and study['old']==source
assert study['worktree']['sha256']=='916ffc1e22f4c4dd3114c47d822c9b9be403cc23fec512b22074bc469ad47862'
read(study['scope']);read(study['worktree'])
original=audit['inventory']['actual/management.unknown.json']
prior_error=doc(original)
sdk_ref=doc(audit['inventory']['actual/sources-held.json'])['refs']['SDK']
assert sdk_ref['sha256']=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'

import ast
from copy import deepcopy
if not __debug__:raise RuntimeError()
actual=checked(ROOT/'G2_V1238_NATIVE_REPORT_RETURN_BOUNDARIES_V1'/'observations'/'actual.json',
 'c6a2ed09a4bbbbbbede0139c7abd73365af226b833d4bf959068186d7d5e9254')
result=doc(actual)
intent=doc(result['intent'])
assert intent['binding']==binding and intent['anchor']==result['anchor']==ledger
assert intent['code']['sha256']=='44dce98ba222b84115e28c7edada0e824e777164b810def64b3f1d41930611d8'
read(intent['code'])
assert intent['old_body']==original and intent['max_per_case']==1
assert result['attempts_remaining']==result['formal_role_starts']==result['automatic_retries']==result['protected_writes']==0
assert result['state']=='ORDINARY_NOTICE_DISTINGUISHES_RETURN_FROM_SAME_CONTENT_FAILURE'
def split(row):
    raw=read(row)
    start=raw.index(b'def retained_report(')
    end=raw.index(b'def remaining_seconds(',start)
    assert raw.count(b'def retained_report(')==1
    compile(raw,row['path'],'exec')
    return raw[:start],digest(raw[start:end]),raw[end:]
old=split(source);new=split(study['worktree'])
assert old[::2]==new[::2] and old[1]==study['old_body_sha256'] and new[1]==study['new_body_sha256']
assert study['source_growth']==study['worktree']['bytes']-source['bytes']==533
previous=read(audit['inventory']['actual/outside.collector.stdout.raw']).splitlines(keepends=True)[-1]
assert read(result['old_replay'])==previous*2 and 'archive' not in json.loads(previous)
# Only checks recorded facts at this site. No formal identity or role is conferred.
def unique(pairs):
    item=dict(pairs)
    if len(item)!=len(pairs):raise ValueError('duplicate')
    return item
def accepted(wire,facts,meter):
    if type(wire) is not bytes or not (0<len(wire)<=1024 and wire.endswith(b'\r\n') and wire.count(b'\n')==1):return False
    try:
        val=json.loads(wire.decode('ascii'),object_pairs_hook=unique)
        expected=dict(state=prior_error['state'],reason=prior_error['reason'],
            archive=dict(record_returned=True,identity=facts['physical_id'],bytes=original['bytes'],
                sha256=original['sha256'],meter_after_record=meter))
        # Equality of canonical encodings also distinguishes numeric booleans from integer counts.
        return (json.dumps(val,sort_keys=True,allow_nan=False)==json.dumps(expected,sort_keys=True,allow_nan=False)
             and read(facts['file'])==read(original) and meter['live_handles']==meter['process_starts']==0)
    except (ValueError,TypeError,UnicodeError,RecursionError):
        return False
cases=result['cases']
assert tuple(cases)==tuple(intent['cases'])==('complete','flush_exception','close_exception')
assert len({v['physical_id'] for v in cases.values()})==3
outcomes={}
for case,v in cases.items():
    wire=read(v['notice'])
    ack=doc(v['notice'])
    assert ack['state']==prior_error['state']=='UNKNOWN_RETAINED_NO_RETRY' and ack['reason']==prior_error['reason']
    assert v['wait_request_intercepted'] and read(v['file'])==read(original)
    assert v['retention']['normal_reserved']==0 and v['retention']['unknown_reserved']==3755
    steps=['create_once','empty_identity','write_return','underlying_flush_return']
    if case!='flush_exception':steps.append('flush_reported')
    steps.append('underlying_close_return')
    if case!='close_exception':steps.append('close_reported')
    assert v['events']==steps
    diff={k:v['after'][k]-n for k,n in v['before'].items() if type(n) is int and v['after'][k]!=n}
    assert diff==dict(tail_calls=10,tail_read_requests=1080,tail_write_requests=3755,created_files=1,clock_reads=9)
    valid=accepted(wire,v,v['after'])
    assert valid==(case=='complete') and (ack['archive'] is None)==(case!='complete')
    outcomes[case]=dict(record_return_confirmed=valid,notice_bytes=len(wire),file=v['file'],physical_id=v['physical_id'],
       SDK_delta=diff,first_state=ack['state'])
base=cases['complete']
good=read(base['notice'])
def modified(branch,name,value):
    msg=json.loads(good)
    if branch=='top':msg[name]=value
    else:msg['archive'][name]=value
    return json.dumps(msg,separators=(',',':')).encode()+b'\r\n'
bad={'old':previous,'absent':b'','incomplete':good[:-3],'trailing':good+good,
     'oversize':b' '*1024+good,'duplicate_key':b'{"archive":null,'+good[1:],
     'wrong_state':modified('top','state','PASS'),'wrong_reason':modified('top','reason','OTHER'),
     'no_return':modified('a','record_returned',False),'integer_true':modified('a','record_returned',1),
     'other_file':modified('a','identity',cases['flush_exception']['physical_id']),
     'width':modified('a','bytes',3754),'digest':modified('a','sha256','0'*64),
     'counter_substitution':modified('a','meter_after_record',base['before'])}
assert all(not accepted(wire,base,base['after']) for wire in bad.values())
assert not accepted(good,cases['close_exception'],base['after'])
assert result['final']['live_handles']==result['final']['process_starts']==0 and result['final']['created_files']==3
prior_meter=audit['ordinary_telemetry']['before_last_report']
model=deepcopy(prior_meter)
for k,delta in outcomes['complete']['SDK_delta'].items():model[k]+=delta
assert model['tail_write_requests']==audit['retention']['confirmed_four_files']==13421
assert model['tail_calls']==85 and model['tail_read_requests']==14124 and model['clock_reads']==128
totals=dict(schema='g2-v1239-final-return-independent-notice/1',anchor=ledger,input=actual,binding=binding,
   guard=intent['code'],asymmetric=evidence,worktree=study['worktree'],prior_bytes=len(previous),outcomes=outcomes,
   invalid_inputs=list(bad)+['wrong_physical_observation'],old_flush_close_return='UNKNOWN',old_result_preserved=True,
   modeled_full_collector_if_complete=model,maximum_notice=1024,notice_formal_consumer_qualified=False,
   scope=['The archived body in three newly created regular files was held constant. The SDK calls completed underneath the two injected exceptions. No disk outage or real CloseHandle failure is claimed.',
    'The initial fixture used V1193. The notification-only change has only ordinary tests. Provenance, same-process report binding, formal reader integration and protected publication are open.',
    'This verifier rejects mismatched archived identities and expected counters. It relies on the ordinary fixture record and is not a live source witness.',
    'The old final-write outcome and original UNKNOWN remain unchanged. Modeled counters are cross-run arithmetic, not a final SDK observation of V1235.',
    'Wait requests were intercepted and the test harness used explicit CRLF. Child timing and real transport overhead remain open.'],
   formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',
   formal_approved_resources=a['formal_approved_resources'],automatic_retries=0,protected_writes=0)
target=HERE/'notice.actual.json'
body=encode(totals)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),len(totals['invalid_inputs']),model]))
