import ast,json
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace as Box

root=Path.cwd()
def read(row):
    p=Path(row["path"])
    with p.open("rb",buffering=0) as f: raw=f.read(row["bytes"]+1)
    assert len(raw)==row["bytes"] and sha256(raw).hexdigest()==row["sha256"],p
    return raw
def basis(v):
    m=json.loads((root/f"G2_{v}_PARTIAL_LEDGER_V1.json").read_bytes())
    assert m["state"]=="COMMITTED" and m["revision"]==v
    return m["acceptance"],json.loads(read(m["acceptance"]))
v801_ref,v801=basis("V801")
binding=json.loads(read(v801["current_physical_binding"]))
roles=binding["native_route"]["source_roles"]
catalogue=binding["catalogue"]
picks={k:roles[k] for k in ("PositiveManager","PositiveDriver","StagedManagerActivation","ManagerActivationReceiver")}
for name in picks:
    assert {"path","bytes","sha256","identity"} <= picks[name].keys()

manager=ast.parse(read(picks["PositiveManager"]))
outer=ast.parse(read(picks["StagedManagerActivation"]))
receiver=ast.parse(read(picks["ManagerActivationReceiver"]))
def top(tree,name):
    node,=(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
    return node
def method(tree,cls,name):
    cls,=(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==cls)
    node,=(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name==name)
    return node
def calls(tree,callee):
    return [n for n in ast.walk(tree) if isinstance(n,ast.Call) and ast.unparse(n.func)==callee]
def fn(node,env):
    exec(compile(ast.Module(body=[node],type_ignores=[]),"<v802-current-read-site>","exec"),env)
    return env[node.name]
def require(ok,reason):
    if not ok: raise ValueError(reason)

configure=top(manager,"configure_positive_manager")
assert len(calls(configure,"exact"))==1
assert [ast.unparse(n) for n in calls(configure,"exact")[0].args]==["INPUTS","INPUT_BYTES","INPUT_SHA"]
verification=method(receiver,"ManagerActivationReceiver","verify_plan_lease")
assert not calls(verification,"api.read") and len(calls(verification,"api.source_end_identity"))==1
pin_inputs=top(manager,"pin_bootstrap_inputs")
assert len(calls(pin_inputs,"pinned_bootstrap_original"))==2
assert [ast.unparse(n) for n in calls(pin_inputs,"pinned_bootstrap_original")[0].args][-3:]==["INPUTS","INPUT_BYTES","INPUT_SHA"]
assert [ast.unparse(n) for n in calls(pin_inputs,"pinned_bootstrap_original")[1].args][-2:]==["driver_ref['bytes']","driver_ref['sha256']"]
pin_reader=top(manager,"pinned_bootstrap_original")
assert len(calls(pin_reader,"api.read"))==1 and ast.unparse(calls(pin_reader,"api.read")[0].args[1])=="size + 1"
recipe,=(n for n in manager.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="BOOT_RECIPE_LOADER" for t in n.targets))
embedded=ast.parse(ast.literal_eval(recipe.value))
boot=top(embedded,"read_bootstrap_recipe")
assert len(calls(boot,"original_bytes"))==2
assert [ast.unparse(n.args[1]) for n in calls(boot,"original_bytes")]==["recipe['plan']","recipe['driver']"]
assert ast.unparse(calls(boot,"sys.stdin.buffer.read")[0].args[0])=="width + 1"

limit=131072
sample=b"x"*limit
checksum=sha256(sample).hexdigest()
did=catalogue["positive_bootstrap_originals"]["PositiveDriver"]
fsid="a"*48
where=str(root/"UNISSUED_MODEL_PLAN_DO_NOT_OPEN.json")
class Memory:
    def __init__(self,body):
        self.body,self.offset,self.requests=body,0,[]
    def read(self,width):
        self.requests.append(width)
        part=self.body[self.offset:self.offset+width]
        self.offset+=len(part)
        return part
    def __enter__(self): return self
    def __exit__(self,*_): pass
def activate_outer(body):
    stream=Memory(body)
    caller=Box(plan_path=where,plan_original=Box(closed=False),ordinary=Box(closed=False))
    marker={"identity":fsid,"bytes":len(body)}
    caller.api=Box(identity=lambda *_,**kw:marker, descriptor=lambda *args:{"owner":"S-1-5-32-544","protected":True,"raw":b"x"},
                   allowed_mask=lambda *a:0,read=lambda _,n:stream.read(n),source_end_identity=lambda *a:None)
    check=fn(method(outer,"StagedManagerActivation","verify_published_plan"),
             {"require":require,"lowercase_hex":lambda v,n:type(v) is str and len(v)==n,"sha256":sha256,"READ_CHUNK":16384})
    check(caller,{"path":where,"identity":fsid,"bytes":len(body),"sha256":sha256(body).hexdigest()},
          len(body),sha256(body).hexdigest())
    return stream.requests
parent_reads=activate_outer(sample)
assert parent_reads==[16384]*8+[1]
prebudget=Memory(sample)
decode=fn(top(manager,"exact"),{"require":require,"sha256":sha256})
assert decode(Box(open=lambda *_,**kw:prebudget),limit,checksum)==sample
assert prebudget.requests==[limit+1]
decoder=fn(top(embedded,"original_bytes"),{"require_boot":require,"source_file_id":lambda source:fsid,"sha256":sha256})
kid=Memory(sample)
assert decoder(kid,{"identity":fsid,"bytes":limit,"sha256":checksum})==sample
assert kid.requests==[limit+1]
plan_passes=[{"actor":"launcher","call":"V733 verify_published_plan","requested":sum(parent_reads),"read_calls":len(parent_reads)},
            {"actor":"manager","call":"V784 configure_positive_manager/exact","requested":sum(prebudget.requests),"read_calls":1,"pre_own_budget":True},
            {"actor":"manager","call":"V784 pin_bootstrap_inputs/pinned_bootstrap_original","requested":limit+1,"read_calls":1},
            {"actor":"observer bootstrap","call":"V784 original_bytes(plan)","requested":sum(kid.requests),"read_calls":1}]
plan_charge=sum(row["requested"] for row in plan_passes)
driver_charge=2*(did["bytes"]+1)
assert plan_charge==524292 and driver_charge==85476
assert v801["read_scope"]["runtime_named_read_requests"]==43208651
total=v801["read_scope"]["runtime_named_read_requests"]+plan_charge+driver_charge+187149
assert total==44005568

print(json.dumps({"V801_basis":v801_ref,"protected_roles":{role:{k:row[k] for k in ("path","bytes","sha256","identity")}
                                                           for role,row in picks.items()},
                  "plan_reads":plan_passes,"sole_plan_size_bound":limit,"plan_request_formula":"4*L+4",
                  "plan_read_requests_at_bound":plan_charge,
                  "activation_receiver_full_body_reads":0,"driver_inherited_full_reads":2,
                  "driver_named_read_requests":driver_charge,"sdk_prebudget_bytes":187149,
                  "current_subtotal_including_V801_runtime_intake_once":total,
                  "separate_bootstrap_wire_request_formula":"wire_width+1",
                  "caps_exclude":"Actual plan does not exist. Whole startup, transport metadata, release, terminations and first failures still open.",
                  "formal_starts":0},ensure_ascii=False))
