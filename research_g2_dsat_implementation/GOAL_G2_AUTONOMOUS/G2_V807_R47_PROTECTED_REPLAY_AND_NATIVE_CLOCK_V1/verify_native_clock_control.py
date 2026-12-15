import ast
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys,time
from types import ModuleType, SimpleNamespace as Box

root=Path.cwd()
def pin(r):
    p=Path(r["path"])
    with p.open("rb",buffering=0) as stream: raw=stream.read(r["bytes"]+1)
    assert len(raw)==r["bytes"] and sha256(raw).hexdigest()==r["sha256"],p
    return raw
def basis(v):
    l=json.loads((root/f"G2_{v}_PARTIAL_LEDGER_V1.json").read_bytes())
    assert l["revision"]==v and l["state"]=="COMMITTED"
    return l["acceptance"],json.loads(pin(l["acceptance"]))

v806_ref,v806=basis("V806")
records=v806["manager_clock_candidate_and_controls"]["artifacts"]
base=json.loads(pin(basis("V805")[1]["native_base_prebinding"]["draft"]))
physical=json.loads(pin(records["physical_input"]))
sdk_row,=(row for row in physical["catalogue"]["observer_source_records"] if row["role"]=="SDK")
sdk=ModuleType("_g2_v807_real_monotonic")
sdk.__file__=sdk_row["path"]
sys.modules[sdk.__name__]=sdk
exec(compile(pin(sdk_row),sdk.__file__,"exec",dont_inherit=True),sdk.__dict__)
limits=sdk.default_limits()
limits["R2"]["owners"]["manager"]["starts"]=1
outer=sdk.new_budget(limits)
plan=deepcopy(base)
assert not plan["dispatch_enabled"]
plan.update(dispatch_enabled=True,formal_approved_resources={f"R{i}":{"model_only":True} for i in range(1,9)},
            manager_limits=limits,run_directory=str(root/"G2_NATIVE_FORMAL_ATTEMPT_000000"))
plan["native_positive"].update(authority_birth={"pid":10,"created":123,"exited":0},observer_limits={},authority_limits={},
                               terminal_timeout_ms=1000,authority_endpoint=r"\\.\pipe\g2-native-authority-v670-"+"b"*32)
plan["issuer_formal_contract"].update(state="APPROVED",formal_resources_approved=True,formal_P_creates_allowed=1,
     commit_witness={"authority_pid":10,"authority_created":"123","endpoint":r"\\.\pipe\g2-native-commit-v684-"+"c"*32})
code=Path(records["prior"]["path"]).parent
functions={"require","positive_hex","valid_authority_endpoint","validate_admin_console",
           "require_commit_witness_contract","require_bootstrap_source_path","configure_positive_manager"}
raw=sdk.bounded_canonical(plan,131072)
plan_ref={"path":str(code/"V807_TIMING_CONTROL_ONLY.json"),"identity":"1"*48,"bytes":len(raw),"sha256":sha256(raw).hexdigest()}
assert not Path(plan_ref["path"]).exists() and not Path(plan["run_directory"]).exists()

def definitions(row,patched):
    names=functions|({"manager_transport_budget"} if patched else set())
    parsed=ast.parse(pin(row))
    nodes=[node for node in parsed.body if isinstance(node,ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes}==names
    d={"Path":Path,"json":json,"CODE":code,"BASE":root,"ROLE_RUN":plan["scope"],"plan":None,"exact":lambda *args:raw,
       "sdk":Box(moment_ns=sdk.moment_ns,new_budget=sdk.new_budget,Win32=lambda budget:budget)}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),"<v807-current-timing-control>","exec"),d)
    return d
old=definitions(records["prior"],False)
new=definitions(records["source"],True)
time.sleep(0.05)
old["configure_positive_manager"](plan_ref)
auth,pipe=object(),object()
registrar=Box(channel=Box(authority=auth,pipe=pipe,api=Box(budget=outer)))
bound=new["manager_transport_budget"](auth,pipe,registrar)
assert bound is outer
new["configure_positive_manager"](plan_ref,bound)
old_work=old["api"].work_until_ns-outer.work_until_ns
old_tail=old["api"].tail_until_ns-outer.tail_until_ns
new_work=new["api"].work_until_ns-outer.work_until_ns
new_tail=new["api"].tail_until_ns-outer.tail_until_ns
assert old_work==old_tail and old_work>=40_000_000
assert new_work==new_tail==0
assert sdk.deadline_arguments(new["api"])==sdk.deadline_arguments(outer)
print(json.dumps({"state":"PASS_REAL_MONOTONIC_CONFIGURATION_CONTROL","basis":v806_ref,
                  "legacy_work_extension_ns":old_work,"legacy_tail_extension_ns":old_tail,
                  "candidate_work_extension_ns":new_work,"candidate_tail_extension_ns":new_tail,
                  "only_configuration_definitions_executed":True,"formal_starts":0,"protected_writes":0},ensure_ascii=False))
