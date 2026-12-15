"""Static standard Win32 snapshot accounting successor; never launch the candidate."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'
D=R/'R56_NAMED_RECEIPT_V3_SNAPSHOT_ACCOUNT_CANDIDATE_V1'
assert not D.exists()
locked=json.loads((R/'R56_NAMED_RECEIPT_V3_REVIEW_LEDGER_V1.json').read_bytes())
for name in ('supervisor.py','launch.py','build_actual.json','stage_actual.json'):
    path=OLD/name;raw=path.read_bytes();pin=next(x for x in locked['items'] if x['path']==str(path))
    assert len(raw)==pin['bytes'] and hashlib.sha256(raw).hexdigest()==pin['sha256']
source=(OLD/'supervisor.py').read_text()
snapshot_path=R/'R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1'/'supervisor_v2.py.txt'
raw=snapshot_path.read_bytes();assert hashlib.sha256(raw).hexdigest()=='22e31899ab42c762979a55887fc02c72ce7a89466619b4247f87abe1e9e8fd2b'
old_snapshot=ast.get_source_segment(raw.decode(),next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name=='snapshot'))
new_snapshot=old_snapshot.replace('width = wintypes.DWORD(32768)','width = wintypes.DWORD(512)',1)
assert new_snapshot!=old_snapshot
for needle,charge in (
 ('    if k.GetProcessTimes(handle,','    snapshot_charge(32)\n'),
 ('    if k.QueryFullProcessImageNameW(handle,','    snapshot_charge(1024)\n'),
 ('    if k.IsProcessInJob(handle,','    snapshot_charge(4)\n')):
    assert new_snapshot.count(needle)==1;new_snapshot=new_snapshot.replace(needle,charge+needle,1)
prefix='''snapshot_query_cost = {"native_calls": 0, "read_requests": 0, "limit_calls": 12, "limit_requests": 4240}

def snapshot_charge(request):
    if (snapshot_query_cost["native_calls"] + 1 > snapshot_query_cost["limit_calls"]
            or snapshot_query_cost["read_requests"] + request > snapshot_query_cost["limit_requests"]):
        raise RuntimeError("SNAPSHOT_QUERY_BUDGET")
    snapshot_query_cost["native_calls"] += 1
    snapshot_query_cost["read_requests"] += request

'''
line='exec(compile(ast.fix_missing_locations(ast.Module(body=[snapshot_node], type_ignores=[])), "<v2-snapshot>", "exec"))'
assert source.count(line)==1;source=source.replace(line,prefix+new_snapshot,1)
needle='    event("SUPERVISION_TERMINAL", state=result["state"], roles=len(result["roles"]))'
assert source.count(needle)==1
source=source.replace(needle,'    result["snapshot_query_cost"] = dict(snapshot_query_cost)\n'+needle,1)
ast.parse(source)
# Remove the two intended changes and prove the remainder of the controller AST identical.
restored=source.replace(prefix+new_snapshot,line,1).replace('    result["snapshot_query_cost"] = dict(snapshot_query_cost)\n','',1)
assert ast.dump(ast.parse(restored))==ast.dump(ast.parse((OLD/'supervisor.py').read_text()))
D.mkdir();items=[]
for name,data in {'supervisor.py':source.encode(),'launch.py':(OLD/'launch.py').read_bytes(),
                 'build_actual.json':(OLD/'build_actual.json').read_bytes()}.items():
    with (D/name).open('xb') as f:f.write(data)
    items.append({'path':str(D/name),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
record={'schema':'r56-named-v3-snapshot-account-stage/1','state':'PASS_STATIC_CANDIDATE_NOT_ACTIVATED',
 'supervisor_sha256':items[0]['sha256'],'items':items,'old_frozen_entry':str(OLD),
 'difference':'snapshot image capacity 32768 to 512 WCHAR; charge each of three native queries; record costs',
 'guard_binary_changed':False,'receiver_binary_or_code_changed':False,'custody_and_source_gates_unchanged':True,
 'actual_original_snapshot_calls':3,'candidate_snapshot_calls':3,'per_snapshot_native_call_delta':0,
 'old_snapshot_unmetered_request_bytes':65572,'candidate_per_snapshot_request_bytes':1060,
 'normal_two_snapshots_old_requests':131144,'normal_two_snapshots_candidate_requests':2120,
 'normal_request_reduction_against_corrected_baseline':129024,
 'old_snapshot_meter_charge':0,'new_snapshot_meter_charge':2120,
 'accounting_rule':'unmetered old requests are liabilities; no negative budget credit against an old zero charge',
 'private_helper_caps':{'native_calls':12,'requested_bytes':4240},
 'formal_native_starts':0,'candidate_or_receiver_starts':0,'activation':'PENDING_CURRENT_RUNTIME_SCOPE_CLARIFICATION',
 'whole_R1_R8':'UNKNOWN'}
with (D/'stage_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps({'state':record['state'],'supervisor_sha256':record['supervisor_sha256'],
 'old_two_requests':131144,'new_two_requests':2120,'runtime_operations':0}))
