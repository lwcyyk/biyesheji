from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType

root=Path.cwd()
def pin(r):
    path=Path(r["path"])
    with path.open("rb",buffering=0) as source: raw=source.read(r["bytes"]+1)
    assert len(raw)==r["bytes"] and sha256(raw).hexdigest()==r["sha256"],path
    return raw
def basis(rev):
    marker=json.loads((root/f"G2_{rev}_PARTIAL_LEDGER_V1.json").read_bytes())
    assert marker["revision"]==rev and marker["state"]=="COMMITTED"
    return marker["acceptance"],json.loads(pin(marker["acceptance"]))

v801_ref,observed=basis("V801")
v802_ref,plan=basis("V802")
binding=json.loads(pin(observed["current_physical_binding"]))
sdk_row,=(row for row in binding["catalogue"]["observer_source_records"] if row["role"]=="SDK")
sdk_ref={key:sdk_row[key] for key in ("path","bytes","sha256")}
src=pin(sdk_ref)
sdk=ModuleType("_g2_v804_prebudget_contract")
sdk.__file__=sdk_ref["path"]
sys.modules[sdk.__name__]=sdk
exec(compile(src,sdk_ref["path"],"exec",dont_inherit=True),sdk.__dict__)

default=sdk.default_limits()
default_proof=sdk.reservation_proof(default)
m_old=default["R2"]["owners"]["manager"].copy()
assert m_old["work_read_bytes"]==20*1024*1024
assert m_old["starts"]==6
runtime=observed["read_scope"]["runtime_named_read_requests"]
prebudget=plan["conditional_read_account"]
max_plan=prebudget["sole_plan_size_bound"]
driver_request=prebudget["protected_roles"]["PositiveDriver"]["bytes"]+1
assert prebudget["driver_named_read_requests"]==2*driver_request and len(prebudget["plan_reads"])==4
manager_extra=driver_request+max_plan+1
conditional=runtime+manager_extra
assert conditional==43382462
manager_model=deepcopy(default)
manager_model["R2"]["owners"]["manager"].update(work_read_bytes=conditional,starts=1)
assert manager_model["R2"]["owners"]["manager"]["starts"]==1

def reject(label,callback,expected):
    try: callback()
    except sdk.HostRefusal as exc:
        assert str(exc)==expected,(label,str(exc))
        return str(exc)
    raise AssertionError(label)

# Conditioning only a numeric owner row cannot satisfy the older global limits.
revision_global_refusal=reject("owner_without_global",lambda:sdk.reservation_proof(manager_model),"CC02_JOINT_RESERVATIONS")
sum_for_prior_owners=sum(row["instances"]*row["work_read_bytes"] for row in manager_model["R2"]["owners"].values())
manager_model["R2"]["work_read_bytes"]=sum_for_prior_owners
partial=sdk.reservation_proof(manager_model)
assert partial["R2_R6"]["work_read_bytes"]==sum_for_prior_owners

def load_read_meter(limits,amount):
    budget=sdk.new_budget(limits,role="manager")
    left=amount
    while left:
        width=min(left,65536)
        try:
            budget.charge("MODEL_ONLY_MAPPED_BODY_READ",read=width)
        except sdk.HostRefusal as error:
            return {"issue":str(error),"read_requested_before_refusal":budget.read_requests,
                    "read_attempts_before_refusal":budget.calls,"refused_amount":width}
        left-=width
    return {"issue":None,"read_requested":budget.read_requests,"read_attempts":budget.calls}

old_boundary=load_read_meter(default,runtime)
exact=load_read_meter(manager_model,conditional)
short=deepcopy(manager_model)
short["R2"]["owners"]["manager"]["work_read_bytes"]-=1
conditional_short=load_read_meter(short,conditional)
assert old_boundary["issue"]=="CC02_WORK_READ_LIMIT" and old_boundary["read_requested_before_refusal"]==m_old["work_read_bytes"]
assert exact["issue"] is None and exact["read_requested"]==conditional
assert conditional_short["issue"]=="CC02_WORK_READ_LIMIT"
assert default["R2"]["work_read_bytes"] < conditional
assert "authority" not in default["R2"]["owners"]
print(json.dumps({"V801_actual_basis":v801_ref,"V802_plan_account":v802_ref,"current_pinned_SDK":sdk_ref,
                  "default_manager":m_old,"historical_R2_global_work_read":default["R2"]["work_read_bytes"],
                  "actual_runtime_intake":runtime,"excess_of_runtime_alone_over_manager_default":runtime-m_old["work_read_bytes"],
                  "manager_conditional":"43251390 + plan_length",
                  "manager_plan_and_driver_max_read_requests":manager_extra,"manager_R2_known_selected_at_max_plan":conditional,
                  "hypothetical_same_other_default_owners_total":sum_for_prior_owners,
                  "default_has_independent_authority_owner":False,"owner_only_change_global_refusal":revision_global_refusal,
                  "read_request_model":{"default":old_boundary,"one_byte_short":conditional_short,"exact_for_selected_known_terms":exact},
                  "formal_starts":0},ensure_ascii=False))
