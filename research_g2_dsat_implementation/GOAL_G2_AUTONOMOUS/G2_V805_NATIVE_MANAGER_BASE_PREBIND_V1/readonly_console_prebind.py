from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from types import ModuleType

root=Path.cwd()
def pin(r):
    p=Path(r["path"])
    with p.open("rb",buffering=0) as s:
        data=s.read(r["bytes"]+1)
    assert len(data)==r["bytes"] and sha256(data).hexdigest()==r["sha256"],p
    return data
def accepted(v):
    l=json.loads((root/f"G2_{v}_PARTIAL_LEDGER_V1.json").read_bytes())
    assert l["state"]=="COMMITTED"
    return l["acceptance"],json.loads(pin(l["acceptance"]))
basis,v800=accepted("V800")
v801_ref,v801=accepted("V801")
binding=json.loads(pin(v800["native_V785"]["physical_binding"]))
assert v801["current_physical_binding"]==v800["native_V785"]["physical_binding"]
pkg=json.loads(pin(binding["package"]))
old=json.loads(pin(binding["protected_exit"]))
expect=pkg["console"]
assert old["parent_pid"]==expect["pid"]==11848 and str(old["parent_created"])==expect["created"]
assert old["native_exit"]==0 and old["stdout_eof"] and old["stderr_eof"]
roles=binding["native_route"]["source_roles"]
assert roles["PositiveDriver"]["identity"]==binding["catalogue"]["positive_bootstrap_originals"]["PositiveDriver"]["identity"]
assert roles["PositiveManager"]["identity"]==binding["catalogue"]["positive_bootstrap_originals"]["PositiveManager"]["identity"]

seed=root/"G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
raw=seed.read_bytes()
assert len(raw)==15435 and sha256(raw).hexdigest()=="bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df"
pub=ModuleType("_g2_v805_readonly_console_pins")
pub.__file__=str(seed)
exec(compile(raw,str(seed),"exec",dont_inherit=True),pub.__dict__)
sdk,api=pub.sdk_api()
result={"formal_starts":0,"protected_writes":0,"read_only_scope":True,"physical_route":v800["native_V785"]["physical_binding"],
        "predecessor_site_console":expect,"runtime_preflight":v801_ref,"site_basis":basis}
with ExitStack() as scope:
    api.budget.charge("OpenProcess_bound_console_query_wait")
    proc=scope.enter_context(sdk.OwnedHandle(api,api.OpenProcess(0x101000,False,expect["pid"]),"V805_bound_console_original"))
    identity=api.fingerprint(proc,expected_pid=expect["pid"])
    assert str(identity["created"])==expect["created"] and identity["image"]==expect["image"]
    assert not identity["exited"] and not identity["in_job"] and not api.wait(proc,0)
    token=api.token(proc)
    assert token["type"]==1 and token["elevated"]==1 and not token["appcontainer"] and token["user_sid"]==sdk.OWNER_SID
    assert api.fingerprint(proc,expected_pid=expect["pid"])==identity and not api.wait(proc,0)
    result["console_original"]={"pid":identity["pid"],"created":str(identity["created"]),
                                "image":identity["image"],"in_job":identity["in_job"],
                                "same_owner":True,"primary":True,"elevated":True,"appcontainer":False,"live_on_both_checks":True}
assert api.budget.live_handles==0 and not api.budget.retained
result["state"]="PASS_BOUND_CONSOLE_PRIMARY_TOKEN_READONLY_CURRENT_MATCH"
result["meter"]=api.budget.snapshot()
print(json.dumps(result,ensure_ascii=False))
