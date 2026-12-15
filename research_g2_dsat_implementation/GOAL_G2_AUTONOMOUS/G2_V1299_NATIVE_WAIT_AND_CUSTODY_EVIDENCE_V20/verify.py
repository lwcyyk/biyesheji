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
ledger=checked(ROOT/"G2_V1290_PARTIAL_LEDGER_V1.json","b6c437890fe59f45dec69853e42538738a96029d173ca2aa19686f62955a304c")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1290'
assert prior['acceptance']['sha256']=='e24c631bd36aecad099ee328c6e40684be5d54e49ff505da9077b9be619da0f7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import re
assert __debug__
e=checked(ROOT/'G2_V1298_NATIVE_TIME_WINDOW_FINAL_READBACK_V1'/'independent.json','9d9a5820382772f64c2fee79d4f564c6d44eefa5a3c9974d7f458ec5eaa9fd2a')
receipt=doc(e)
refs={f'V{j}':receipt['inputs'][key] for j,key in enumerate(('ack','audit','first_pair','conditional','compiled','second_pair','wait'),1291)}
refs['V1298']=e
b,c,d,f,g,h,i,j=[doc(x) for x in refs.values()]
assert all(x['anchor']==ledger for x in (b,c,d,f,g,h,i,j))
checks=dict(V1291=doc(b['intent'])['program'],V1292=checked(Path(refs['V1292']['path']).with_name('verify.py'),'d4769904868d8559aee43d1f4cd741a11505c20a4e31ed0a0c7544580d208e8e'),
 V1293=d['builder'],V1294=checked(Path(refs['V1294']['path']).with_name('verify.py'),'13b34ea771cffdd5b22eeb524db92434094f2fb256eddcd8f9cb22f5d7cee001'),
 V1295=doc(g['intent'])['checker'],V1296=h['source'],V1297=receipt['harness'],V1298=receipt['verifier'])
old=a['native_V1286_to_V1288_common_barrier_reservation']['candidate']
base=doc(old)
previous=a['thesis_V1289_native_common_window']['paper']
for x in (previous,*checks.values(),*receipt['inventory']):read(x)
paper=checked(HERE/'G2_NATIVE_WAIT_AND_CUSTODY_V20.md','4826afc6416e6d33550755f5731f55d2e67a02be41f59ad3e9e6bfa632baff7b')
body=read(paper).decode()
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',body)]
assert len(set(links))==len(links)==11 and set(links)=={Path(x['path']) for x in (previous,receipt['scope'],old,*refs.values())}
widths=[sum(len(read(row[tag])) for row in z['components'].values()) for z,tag in ((base,'prior'),(base,'local'),(d,'local'),(h,'local'))]
assert widths[0]==108068 and widths[-1]==121005 and [widths[-1]-x for x in widths[:3]]==[12937,9579,2149]
assert h['header_agreement']==dict(tested=5000,numeric_pass=1499,rejected=3501,first_rejected=1500,margin_at_1499_ms=1)
assert c['conditional_gap_vs_S_ms']==dict(work=15000,read=20000,hard=25000)
assert [c['actual_reader'][x]['final_peek_ns'] for x in ('last','after_last')]==[652478000,649933800]
assert f['terminal_timeout_interval_test_only']==dict(first=72001,last=72899,count=899,tested=72500)
assert f['arithmetic']['manager_slack_ms']==1000
assert 'return returned and sdk.moment_ns() < stop' in read(receipt['method']).decode()
intent=doc(i['intent'])
def timely(signal,stamp,deadline):
    return signal and stamp<deadline
strict={}
for name,info in i['timings'].items():
    w=doc(info)
    call,=w['calls']
    base_ts=w['clock_values'][0]
    stop=min(intent['work'],intent['hard']-5000000000,base_ts+intent['inputs'][name].get('manager_observer_wait_ms',60000)*1000000)
    assert not timely(True,stop,stop) and timely(True,stop-1,stop) and not timely(False,stop-1,stop)
    assert timely(call['signaled'],w['clock_values'][-1],stop)==w['returned']==(name=='longer_control')
    if call['signaled']:assert call['returned']<=w['clock_values'][1]<=w['observed']<stop
    t=doc(i['terminal'][name])
    out=read(t['stdout'])
    assert len(out)==50 and len(out.splitlines())==2 and read(t['stderr'])==b''
    assert t['exit']==0 and t['close_returned'] and t['streams_ended']
    elapsed=call['returned']-call['before']; close=t['after']-w['observed']
    assert all(x in body for x in (str(t['original']['pid']),format(call['request_ms'],','),f'{elapsed/1e9:.7f}',f'{close/1e9:.7f}'))
    strict[name]=dict(first=w['returned'],live=w['live_after_return'],cutoff=stop,elapsed_ns=elapsed,delay_to_close_ns=close)
audit=checked(HERE/'EXPERIMENT_AUDIT.json','0644a50fbff84165cff11ef14570005bb1a5e29522350b5d359e524688803d0b')
r=doc(audit)
for k,v in r['audited_input_hashes'].items():
    p=ROOT/k
    if p==Path(paper['path']):p=Path(r['trace_path'])/'original-draft.md'
    assert 'sha256:'+digest(p.read_bytes())==v
record=dict(schema='g2-v1299-native-wait-evidence/1',anchor=ledger,refs=refs,previous=previous,checkers=checks,
    paper=paper,links=len(links),scope=receipt['scope'],baseline=old,pair_widths=widths,strict=strict,
    audit=audit,initial_audit_status=r['verdict'],review_scope='draft only, same-family provisional',initial_checker_exit_independent='UNKNOWN',
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),formal_dispatch_allowed=False,goal_complete=False,
    formal_native_starts=0,formal_native_remaining=1)
dest=HERE/'evidence_index.json'
data=encode(record)
if dest.exists():assert dest.read_bytes()==data
else:create(dest,data)
print(json.dumps([ref(dest,data),strict]))
