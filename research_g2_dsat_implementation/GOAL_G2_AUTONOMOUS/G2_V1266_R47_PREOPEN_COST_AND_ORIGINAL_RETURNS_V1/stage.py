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

import difflib
def change(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
def store(name,data):
    path=HERE/name
    if path.exists():assert path.read_bytes()==data
    else:create(path,data)
    return ref(path,data)
def functions(src):
    return {n.name:ast.dump(n) for n in ast.parse(src).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
old_text=original.decode()
assert '\r' not in old_text
marker='    path = inputs["output_root"] / name\n'
new=change(old_text,marker,"    # The observer runs serially. Five events each require two RSS calls and\n    # a file operation. The separate pre-close check requires another pair.\n    # Preflight consumes no counters. Each actual call is still charged below.\n    assert_case_invariants(all(h[\"stream\"].closed and h.get(\"close_returned\") is True\n                               for h in inputs[\"native_handles\"]), \"OWNED_PRIOR_CLOSE_UNCONFIRMED\")\n    native_used = sum(v for k, v in audit.counts.items() if \"/NATIVE/\" in k)\n    assert_case_invariants(len(audit.events) + 5 <= audit.limits[\"observation_events\"],\n                           \"EVIDENCE_FILE_OBSERVATION_RESERVE\")\n    assert_case_invariants(native_used + 17 <= audit.limits[\"native_api_calls\"],\n                           \"EVIDENCE_FILE_NATIVE_RESERVE\")\n"+marker)
new=change(new,'    inputs["native_handles"].append({"stream": stream, "path": str(path), "close_attempted": False})',
    '    inputs["native_handles"].append({"stream": stream, "path": str(path), "close_check_started": False,\n'
    '                                     "close_attempted": False, "close_returned": False})')
lo=new.index('    for item in inputs.get("native_handles", []):',new.index('def close_owned_resources'))
hi=new.index('\n\ndef record_bounded_failure',lo)
new=new[:lo]+"    for item in inputs.get(\"native_handles\", []):\n        if item[\"stream\"].closed:\n            assert_case_invariants(item.get(\"close_returned\") is True, \"OWNED_CLOSE_UNCONFIRMED\")\n            continue\n        assert_case_invariants(not item[\"close_attempted\"] and not item[\"close_check_started\"],\n                               \"OWNED_CLOSE_UNCONFIRMED\")\n        item[\"close_check_started\"] = True\n        audit.check()\n        ev = audit.event(\"EVIDENCE_IO\", \"close\", \"NATIVE\")\n        item[\"close_attempted\"] = True\n        item[\"stream\"].close()\n        item[\"close_returned\"] = True\n        ev[\"outcome\"] = \"RETURNED\"\n        assert_case_invariants(item[\"stream\"].closed, \"OWNED_CLOSE_UNCONFIRMED\")\n"+new[hi:]
changed=sorted(k for k,v in functions(old_text).items() if functions(new)[k]!=v)
assert changed==['close_owned_resources','emit_owned_evidence']
assert set(functions(old_text))==set(functions(new))
dn='test_dsat_runner_poison_classification_r1266.py'
sn='run_dsat_poison28_supervisor_r1266.py'
driver_target=Path(source['path']).with_name(dn)
outer_target=Path(supervisor['path']).with_name(sn)
old_super=read(supervisor).decode()
driver_sha=digest(new.encode())
updated=change(old_super,source['path'],str(driver_target))
updated=change(updated,supervisor['path'],str(outer_target))
updated=change(updated,source['sha256'],driver_sha)
assert functions(updated)==functions(old_super)
for text,name in ((new,dn),(updated,sn)):compile(text,name,'exec')
assert not driver_target.exists() and not outer_target.exists()
proposal=doc(base['refs']['policy'])
packet=doc(proposal['driver_execution_lock'])
roster=doc(proposal['runtime_origin_lock'])
assert proposal['execution_authorized']==packet['execution_authorized']==roster['execution_authorized']==False
assert packet['input_pins'][source['path']]==source['sha256'] and roster['driver_sha256']==source['sha256']
assert len(packet['input_pins'])==8 and len(roster['files'])==152
for path,h in packet['input_pins'].items():checked(Path(path),h)
old_row,=[i for i in roster['files'] if i['path']==source['path']]
assert old_row['links']==1 and old_row['sha256']==source['sha256']
driver_file=store(dn,new.encode())
outer_file=store(sn,updated.encode())
delta=store('changes.patch',(''.join(difflib.unified_diff(old_text.splitlines(True),new.splitlines(True),source['path'],dn))+
       ''.join(difflib.unified_diff(old_super.splitlines(True),updated.splitlines(True),supervisor['path'],sn))).encode())
# No policy or approval is created. Preserve the original lock and map each affected site for a future build.
pairs={}
for label,old,local,proposed in [('driver',source,driver_file,driver_target),('supervisor',supervisor,outer_file,outer_target)]:
    pairs[label]=dict(predecessor=old,local=local,proposed_path=str(proposed),future_identity=None,
                      size_difference=local['bytes']-old['bytes'],path_difference=len(str(proposed))-len(old['path']))
design=dict(schema='g2-v1266-r47-output-precharge-and-postreturn/1',anchor=ledger,original_control=previous,
  status='WORKSPACE_PAIR_ONLY',pairs=pairs,patch=delta,build_program=ref(Path(__file__),Path(__file__).read_bytes()),
  previous_policy=base['refs']['policy'],previous_execution_lock=proposal['driver_execution_lock'],
  previous_runtime=proposal['runtime_origin_lock'],changed_driver_functions=changed,changed_supervisor_constants=['DRIVER','DRIVER_SHA','SUPERVISOR'],
  frozen_runner=checked(Path(proposal['runner_path']),roster['runner_sha256']),runtime_files_before=len(roster['files']),
  inputs_before=len(packet['input_pins']),closed_steps=['close_check_started','close_attempted','close_returned'],
  local_reserve=dict(native_api_calls=17,observation_events=5),protected_publication=False,
  limits=['Applies to the R812 sequential output writer and known residual counters only. RSS failures, deadlines, uncertain OS returns, loss of power, external custody and complete failure diagnostics remain separate.',
          'The two future destinations have no identity or grant. Current R997 and R812 original pins remain intact. Updating the trusted references, source size and capacities will require evidence of an actual protected release.'],
  formal_approved_resources=a['formal_approved_resources'],formal_dispatch_allowed=False,formal_native_starts=0,
  formal_native_remaining=1,formal_R47_starts=0,formal_R56='NOT_RUN',automatic_retries=0,protected_writes=0)
print(json.dumps([store('staged_pair.json',encode(design)),driver_file,outer_file,pairs['driver']['size_difference']]))
