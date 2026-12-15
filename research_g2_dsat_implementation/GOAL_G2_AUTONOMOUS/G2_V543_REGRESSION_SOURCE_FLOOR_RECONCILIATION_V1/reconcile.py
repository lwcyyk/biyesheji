"""Reconcile selected source reads from immutable historical evidence.

No protected source file or experiment entry is opened. A full-catalogue
read floor is conditional on retaining the named full-body verification.
"""
import ast
import hashlib
import json
from pathlib import Path

BASE=Path(__file__).resolve().parent.parent
CAP=32*1024**2
LOCKS={}
for revision,length,digest in (
    (501,14143,"24443901802da859064527a0a31eb1702adc005e90c243afe8500d2858731bef"),
    (494,48781,"12b600f2d6c456f89d2c59915cb5e75a22a0817641a9db3a62a23241c333e296"),
    (485,8445,"16ec80f6b20ba953acba5595ba6957d3954f7339ed278f8bcdf2cb153ba0dc35"),
    (486,6338,"77c6393fda8be798323e29202b3a8fc56393658bf0b02ac413ee6c334fb4688d"),
):
    LOCKS[revision]={"path":str(BASE/f"G2_V{revision}_PARTIAL_ACCEPTANCE_V1.json"),"bytes":length,"sha256":digest}

def need(ok,reason):
    if not ok:raise ValueError(reason)

def pinned(ref):
    path=Path(ref["path"])
    need(path.is_relative_to(BASE),"READ_ONLY_WORKSPACE_EVIDENCE")
    with path.open("rb",buffering=0) as f:raw=f.read(ref["bytes"]+1)
    need(len(raw)==ref["bytes"] and hashlib.sha256(raw).hexdigest()==ref["sha256"],"EVIDENCE_SOURCE_CHANGED")
    return raw

def read(ref):return json.loads(pinned(ref))
def catalogue(rows):
    by_id={}
    names=set()
    for row in rows:
        name=row["path"].casefold()
        fid=row["identity"]
        need(name not in names and fid not in by_id and len(fid)==48 and row["bytes"]>=0 and
             len(row["sha256"])==64,"CATALOGUE_ID_OR_SHAPE")
        names.add(name);by_id[fid]=(name,row["bytes"],row["sha256"])
    return by_id

def cost(rows):
    objects=len(rows)
    body=sum(r[1] for r in rows.values())
    with_eof=body+objects
    return {"objects":objects,"body_bytes":body,"one_full_read_plus_EOF_per_object":with_eof,
            "gap_against_32_MiB":with_eof-CAP}

def maps(rows,system):
    answer=set()
    for r in rows:
        if r["kind"]!="system":continue
        fid=r["identity"]
        need(fid in system and system[fid][0]==r["path"].casefold() and r["status"]==0,"MAPPED_SOURCE_BINDING")
        answer.add(fid)
    return answer

def r56(records):
    v501=records[501]["R56"];v494=records[494]["R56"]
    actual=read(v501["raw"])
    scope_path=BASE/"G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1/scope.json"
    scope_ref={"path":str(scope_path),"bytes":39527,"sha256":"0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a"}
    locked=read(scope_ref)["sources"]
    sys=catalogue(actual["images"])
    need(sys==catalogue([r for r in locked if r["kind"]=="system"]),"R56_SYSTEM_CATALOG")
    whole=catalogue(locked+actual["extra_files"])
    need(len(whole)==130 and len(sys)==22,"R56_SOURCE_CARDINALITY")
    w=maps(v501["T01_post_mappings"]["rows"],sys)
    earlier={name:maps(case["observed"]["mappings"],sys) for name,case in v494["cases"].items()}
    union=w.union(*earlier.values())
    need(len(w)==len(union)==12,"R56_LOADED_COMPONENT_UNION")
    missing={k:sys[k] for k in sys.keys()-union}
    selected=v501["partial_joint_account"]
    need(v501["variant_count"]==20 and v501["faults"]==37 and v501["callbacks"]==66 and
         actual["state"]=="PASS_PROTECTED_V26_SINGLE_W_COMPONENT" and actual["terminal_recheck"],"R56_RAW_ACCEPTANCE")
    retained=v501["retained_output_readback"]["read_requested_bytes"]
    return {"scope_ref":scope_ref,"V501_capture":v501["raw"],
            "held_once_full_catalogue":cost(whole),
            "known_component_named_requests":selected["read_requested_bytes"],
            "component_gap_against_32_MiB":selected["read_requested_bytes"]-CAP,
            "separate_post_terminal_inventory":retained,
            "loaded_system_objects_V501":len(w),
            "loaded_system_objects_V494":{n:len(q) for n,q in earlier.items()},
            "observed_cross_component_union":cost({id_:sys[id_] for id_ in union}),
            "held_system_objects_not_seen_loaded":[{"identity":id_,"path":v[0],"bytes":v[1],"sha256":v[2]}
                                                   for id_,v in sorted(missing.items())],
            "nonobserved_body_bytes":sum(r[1] for r in missing.values()),
            "counterfactual_if_only_observed_system_union_were_required":cost({k:v for k,v in whole.items() if k not in missing}),
            "actual_formal_excess":"UNKNOWN_FROM_COMPONENTS",
            "credit_authorized":0,
            "scope_limit":"Boot and W mappings are component snapshots. Formal ROOT/H/L/W live and late mapping closure is absent, so the ten unobserved images receive no savings."}

def r47(records):
    v485=records[485]["R47"];v486=records[486]["R47"]
    readback=v485["readback_stdout"];outer=v486["raw"]
    code=v486["published_candidate"]
    # The compiled gate uses literal references. Parse its workspace source,
    # without importing or running the protected candidate.
    s=BASE/"G2_V478_R47_REBOUND_SYSTEM_RUNTIME_CANDIDATE_V1/run_dsat_poison28_supervisor_r478.py"
    code_ref={"path":str(s),"bytes":85687,"sha256":"713ec86a7e3257436f86db772d04731d59a927a1fb9b6d296dbedeb96edfdd29"}
    need(code["sha256"]==code_ref["sha256"],"R47_PUBLISHED_CANDIDATE_SHA")
    expr=next(n.value for n in ast.parse(pinned(code_ref)).body if isinstance(n,ast.Assign)
              and any(isinstance(t,ast.Name) and t.id=="SYSTEM_RUNTIME_IMAGES" for t in n.targets))
    decl=[]
    for name,detail in zip(expr.keys,expr.values,strict=True):
        label=ast.literal_eval(name.args[0]);identity,size,sha=ast.literal_eval(detail)
        decl.append({"path":label,"bytes":size,"identity":identity,"sha256":sha})
    actual=read(outer);protected=read(readback)
    system=catalogue(actual["images"])
    need(system==catalogue(decl),"R47_EXACT_DUPLICATE_VECTOR")
    pub=[r for r in protected["objects"] if not r["directory"]]
    need(len(pub)==130 and len(system)==22 and not actual["candidate_gate"]["formal_main_called"] and not v486["formal_main_called"],"R47_CONTROL_SCOPE")
    full=catalogue(pub+actual["images"])
    duplicate_body=sum(r[1] for r in system.values())
    early=v486["partial_joint_meter"]["requested_bytes"]
    need(actual["candidate_gate"]["verified"]==22 and
         actual["candidate_gate"]["meter"]==v486["candidate_gate_meter"],"R47_GATE_ACCOUNT")
    return {"original_readback":readback,"same_window_observer":outer,"gate_source":code_ref,
            "held_once_full_catalogue":cost(full),
            "candidate_gate_measured_read_requests":v486["candidate_gate_meter"]["read_requested"],
            "same_22_system_bodies_counted_by_guard_and_candidate":duplicate_body,
            "joint_component_named_requests":early,
            "counterfactual_after_charging_one_system_body_pass":early-duplicate_body,
            "counterfactual_remaining_gap_against_32_MiB":early-duplicate_body-CAP,
            "actual_formal_excess":"UNKNOWN_FROM_COMPONENTS",
            "credit_authorized":0,
            "scope_limit":"Removing one duplicate body pass is an arithmetic sensitivity, not an approved source credit. Current candidate does both reads. A qualified same-handle owner must replace the second hash without changing the guard."}

def main():
    records={i:read(r) for i,r in LOCKS.items()}
    aba=r56(records);abb=r47(records)
    need(aba["held_once_full_catalogue"]["one_full_read_plus_EOF_per_object"]==37064990 and
         abb["held_once_full_catalogue"]["one_full_read_plus_EOF_per_object"]==47536901,"CATALOGUE_READ_FLOOR")
    need(abb["counterfactual_remaining_gap_against_32_MiB"]==16720628,"R47_DEDUP_DIFFERENTIAL")
    print(json.dumps({"schema":"g2-v543-regression-full-catalogue-floor/1","references":LOCKS,"R56":aba,"R47":abb,
                      "formal_starts":0,"formal_values_changed":0,"actual_body_credit":0},ensure_ascii=True,indent=2))

if __name__=="__main__":
    main()
