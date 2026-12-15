import ast
from contextlib import ExitStack, contextmanager
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
from types import ModuleType

root=Path.cwd()
def pin(row):
    p=Path(row["path"])
    with p.open("rb",buffering=0) as stream: raw=stream.read(row["bytes"]+1)
    assert len(raw)==row["bytes"] and sha256(raw).hexdigest()==row["sha256"],p
    return raw
ledger=json.loads((root/"G2_V800_PARTIAL_LEDGER_V1.json").read_bytes())
assert ledger["state"]=="COMMITTED"
current=json.loads(pin(ledger["acceptance"]))
route=json.loads(pin(current["native_V785"]["physical_binding"]))
c=route["catalogue"]
assert len(c["runtime_sources"])==c["runtime_source_count"]==167 and not c["dispatch_enabled"]
assert len(c["positive_bootstrap_originals"])==2
source=c["positive_bootstrap_originals"]["PositiveManager"]
driver=c["positive_bootstrap_originals"]["PositiveDriver"]
observer,=(row for row in c["observer_source_records"] if row["role"]=="Observer")
assert any(row["identity"]==observer["identity"] for row in c["runtime_sources"])
assert any(row["identity"]==observer["identity"] for row in c["protected_role_objects"])
manager=pin(source)
assert manager.count(driver["sha256"].encode("ascii"))==1 and manager.count(observer["sha256"].encode("ascii"))==1
tree=ast.parse(manager)
names={"require","pin_source","recheck","codec_authority","require_codec_descriptor",
       "pin_runtime_sources","recheck_runtime_sources","require_bootstrap_source_path","pinned_bootstrap_original"}
nodes=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in names]
assert {node.name for node in nodes}==names
for required in ("BASE","CODE","PYTHON","SD_OWNERS"):
    node,=(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(k,ast.Name) and k.id==required for k in n.targets))
    nodes.insert(0,node)

path=root/"G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
support_raw=path.read_bytes()
assert len(support_raw)==15435 and sha256(support_raw).hexdigest()=="bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df"
support=ModuleType("_g2_v801_pinned_sdk_readback")
support.__file__=str(path)
exec(compile(support_raw,str(path),"exec"),support.__dict__)
sdk, api= support.sdk_api()
limits=sdk.default_limits()
limits["R2"].update(work_calls=12000,work_read_bytes=64*1024*1024,tail_calls=1024,tail_read_bytes=1024*1024)
limits["R3"]["handles"]=320
api=sdk.Win32(sdk.new_budget(limits))
directory=root/"G2_NATIVE_FORMAL_ATTEMPT_000000"
assert not directory.exists()
ns={"Path":Path,"os":os,"sha256":sha256,"ctypes":ctypes,"wintypes":wintypes,
    "DIRECTORY":directory,"api":api}
exec(compile(ast.Module(body=nodes,type_ignores=[]),source["path"],"exec",dont_inherit=True),ns)
pin_exact=ns["pin_source"]
ok_paths=[]
failed_path=None
def track(stack,row,**kwargs):
    global failed_path
    failed_path=row["path"]
    value=pin_exact(stack,row,**kwargs)
    ok_paths.append(row["path"])
    failed_path=None
    return value
ns["pin_source"]=track
result={"sources_expected":167,"preflight_only":True,"formal_native_starts":0,"protected_writes":0}
try:
    with support.ordinary_actor(sdk,api) as (actor,ordinary), ExitStack() as held:
        result["actor"]=actor
        before=api.budget.snapshot()
        files,parents,guards=ns["pin_runtime_sources"](held,ordinary,c)
        after=api.budget.snapshot()
        keys=("calls","read_requests","write_requests","tail_calls","tail_read_requests","tail_write_requests")
        result["runtime_intake"]={k:after[k]-before[k] for k in keys}
        result.update(sources_held=len(files),parent_count=len(parents),guards=len(guards),
                      live_handles_during_intake=after["live_handles"])
        assert len(files)==167 and len(guards)==8
        driver_original, driver_facts, driver_bytes=ns["pinned_bootstrap_original"](
            held,ordinary,Path(driver["path"]),driver["bytes"],driver["sha256"])
        assert all(driver_facts[k]==driver[k] for k in ("identity","bytes"))
        assert len(driver_bytes)==driver["bytes"] and not driver_original.closed
        result["driver_inheritable_open_no_offer"]={k:driver_facts[k] for k in ("identity","bytes")}
        ns["recheck_runtime_sources"](files,parents,guards,ordinary)
        api.source_end_identity(driver_original,driver_facts)
    assert not api.budget.retained and api.budget.live_handles==0
    result["state"]="PASS_CURRENT_NATIVE_READONLY_INPUT_ORIGINALS"
except (ValueError,AssertionError,OSError) as error:
    result.update(state="REFUSED_READONLY_INPUTS",issue=type(error).__name__+":"+str(error)[:160],
                  failed_source=failed_path,last_verified=ok_paths[-1] if ok_paths else None)
result["sources_opened_and_verified"]=len(ok_paths)
result["final_meter"]=api.budget.snapshot()
assert not directory.exists()
print(json.dumps(result,ensure_ascii=False))
