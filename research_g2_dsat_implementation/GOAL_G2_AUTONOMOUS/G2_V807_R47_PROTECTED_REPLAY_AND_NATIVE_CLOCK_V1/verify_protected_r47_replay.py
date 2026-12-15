import _winapi
import ast
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import runpy

root=Path.cwd()
def ref(path,raw=None):
    if raw is None: raw=path.read_bytes()
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}
def pin(row):
    path=Path(row["path"])
    with path.open("rb",buffering=0) as stream: raw=stream.read(row["bytes"]+1)
    assert ref(path,raw)==row,path
    return raw
def evidence(v):
    marker=json.loads((root/f"G2_{v}_PARTIAL_LEDGER_V1.json").read_bytes())
    assert marker["revision"]==v and marker["state"]=="COMMITTED"
    return marker["acceptance"],json.loads(pin(marker["acceptance"]))
v798_ref,v798=evidence("V798")
pin(v798["binder"])
binder=runpy.run_path(v798["binder"]["path"])
kit=binder["helpers"]()
pkg=json.loads(pin(v798["publication_bundle"]))
state,current=binder["inspect"](kit,pkg)
assert state=="PHYSICAL_SOURCE_BINDING_READY" and current is not None
current["package"]=v798["publication_bundle"]
binding_ref=ref(binder["OUTPUT"])
assert json.loads(pin(binding_ref))==current
assert not current["formal_dispatch_allowed"] and current["formal_starts"]==0
matched=current["current_r47"]["selected"]
assert set(matched)=={"R47Supervisor","R47ArchiveVerifier"}
supervisor=matched["R47Supervisor"]
reader=matched["R47ArchiveVerifier"]
source_ref=lambda row:{key:row[key] for key in ("path","bytes","sha256")}

# Reuse the existing reader that requests read sharing only on the verified file.
_,v791=evidence("V791")
hold_source=v791["frozen_Windows_file_reader"]
helpers=ast.parse(pin(hold_source))
hold_node,=(n for n in helpers.body if isinstance(n,ast.FunctionDef) and n.name=="hold_read")
context={"_winapi":_winapi,"msvcrt":msvcrt,"os":os}
exec(compile(ast.Module(body=[hold_node],type_ignores=[]),hold_source["path"],"exec"),context)
hold=context["hold_read"]
values={}
for name,row in matched.items():
    path=Path(row["path"])
    with hold(path) as stream:
        before=os.fstat(stream.fileno())
        raw=stream.read(row["bytes"])
        eof=stream.read(1)==b""
        after=os.fstat(stream.fileno())
    assert eof and len(raw)==row["bytes"] and sha256(raw).hexdigest()==row["sha256"]
    assert (before.st_dev,before.st_ino,before.st_size,before.st_nlink)==(after.st_dev,after.st_ino,after.st_size,after.st_nlink)
    assert before.st_nlink==1 and before.st_size==row["bytes"] and stream.closed
    sid=f'{before.st_dev:016x}'+before.st_ino.to_bytes(16,"little").hex()
    assert sid==row["identity"],(name,sid,row["identity"])
    compile(raw,row["path"],"exec",dont_inherit=True)
    values[name]=raw
archive={"__name__":"_g2_v807_protected_R47_archive","__file__":reader["path"]}
exec(compile(values["R47ArchiveVerifier"],reader["path"],"exec",dont_inherit=True),archive)
v796_ref,v796=evidence("V796")
assert current["current_r47"]["fixture_basis"]==v796_ref
old=json.loads(pin(v796["actual_join"]))
terminal=json.loads(pin(v796["original_terminal"]))
assert terminal==old["outer"] and old["inner_result_fields_modeled"]
assert terminal["supervisor_source_sha256"]==supervisor["sha256"]
policy=sha256(b"V796 ordinary fixture policy only").hexdigest()
verified=archive["verify_success"](terminal,pin(terminal["stdout"]),pin(terminal["stderr"]),
                            policy_sha256=policy,supervisor_sha256=supervisor["sha256"],
                            witness_path=Path(v796["witness"]["path"]),witness_cap=131072,record_cap=8192,
                            stderr_cap=8192,child_stream_caps={"stdout":64,"stderr":64},hold_read=hold)
assert verified==old["verified"]
print(json.dumps({"state":"PASS_PROTECTED_R47_PAIR_AND_ORDINARY_WITNESS_REPLAY",
                  "current_binding":binding_ref,"selected":matched,"publication":current["publication"],
                  "independent_readback":current["ordinary_readback"],"original_exit":current["protected_exit"],
                  "ordinary_witness_basis":v796_ref,"replayed_witness":verified,
                  "pair_read_requests":sum(row["bytes"]+1 for row in matched.values()),
                  "protected_writes":0,"formal_native_starts":0,"formal_28_54_starts":0},ensure_ascii=False))
