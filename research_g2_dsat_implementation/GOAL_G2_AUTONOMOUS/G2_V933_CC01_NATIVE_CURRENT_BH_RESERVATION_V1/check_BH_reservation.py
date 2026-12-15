"""Join the CC01 reservation and selected current Native evidence producers."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import threading


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
NATIVE = BASE / "G2_V890_NATIVE_ISSUER_BOUNDARY_SAME_BUILD_V1"
CANDIDATE = NATIVE / "CANDIDATE"
MANAGER = BASE / "G2_V928_NATIVE_TRANSPORT_RESERVATION_BINDING_V1/management_host.unapproved_v928.py"
OBSERVER = BASE / "G2_V891_NATIVE_V890_SEVEN_OBJECT_PUBLICATION_V1/g2_native_live_observer_v891.py"
DRIVER = BASE / "G2_V891_NATIVE_V890_SEVEN_OBJECT_PUBLICATION_V1/observer_driver.positive_v891.py"
PINNED = {
    BASE.parent / "2026-11-18_r61/R61_CC01_DECISION_RECORD.json":"073acf19fef7ea98ae655cb0ff191597bdeddb13fce8c3bafda92b22eefe9824",
    BASE.parent / "2026-11-18_r62/R62_PATCH_AND_STATIC_PROOF.json":"57620c3dbd4ad915f959a5680456cc51545dd6993834ccbce22d1c59aa3c5a3a",
    NATIVE / "native_same_build.actual.json":"813ac7176cd91771c06caa228b44aaace9ee531935b6a84a8ca000ba52eb03f7",
    BASE / "G2_V594_NATIVE_RAW_LANE_BH_LEDGER_V1/raw_lanes_and_BH.actual.json":"b2c9c71f09bd01ebdedadbfb81342fd9d7fdaf7a18f45d5cf3973888632bec83",
    BASE / "G2_V596_P14_BH_FRONTIER_CONTROL_V1/frontier_and_copies.actual.json":"3b2f62b88d88c5e70a841ec48cf6f3817788c78904787d27a86f215499b71497",
    BASE / "G2_V892_NATIVE_PHYSICAL_ROSTER_REBIND_V1/protected_source_route.unapproved.json":"127c2f73b3a744f76bd0dcfce7cd403256eb518322ef86b8e526a1e86aaa7071",
    MANAGER:"9754141c5bf7117168e015a109e1e87f61d4b874039ac452855e4ab962d4e6d0",
    OBSERVER:"c6f5b2d2826eabbe072d891ec25cb6025180fcc3a9dbc5271cb7fed2f3fe641b",
    DRIVER:"eebec535a819c81e6bd8bf5678fb210f7468e88bd948b32a99aac895a591ec96",
    Path(r"D:\毕业设计\auth-lifecycle\native\g2_deferred_receipt_publication_v1.h"):
        "e4cd584feffb0a1ac780e3231d8a499f3fa9bad0d4692a66d330e7982404a851",
}


def pin(path, expected, size=None):
    raw = path.read_bytes()
    actual = sha256(raw).hexdigest()
    assert actual == expected and (size is None or len(raw) == size), path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":actual}


def refer(row):
    return pin(Path(row["path"]),row["sha256"],row["bytes"])[0]


def define_number(text, key):
    value, = re.findall(r"^\s*#define\s+"+re.escape(key)+r"\s+(\d+)[UL]*\s*$",text,re.M)
    return int(value)


def claim_width(header, maximum):
    match = re.search(r"return sprintf_s\(claim, G2_READBACK_CLAIM_CAP,(.*?)attempt, file_id",header,re.S)
    template = "".join(json.loads(chunk) for chunk in re.findall(r'"(?:[^"\\]|\\.)*"',match[1]))
    raw = (template.replace("%lld","%d")%("a"*64,"b"*48,maximum,"c"*64)).encode("ascii")
    assert json.loads(raw)["bytes"] == maximum
    assert len(raw) < define_number(header,"G2_READBACK_CLAIM_CAP")
    return len(raw)


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def manager_local_test(raw, widths):
    source = ast.parse(raw)
    retention, = (n for n in source.body if isinstance(n,ast.ClassDef) and n.name=="ManagerRetention")
    env = {"threading":threading,"require":require}
    exec(compile(ast.Module(body=[retention],type_ignores=[]),str(MANAGER),"exec"),env)
    src = env["ManagerRetention"]
    normal = sum(widths.values())
    meter = src(normal+1,1)
    for name,width in widths.items():
        meter.charge(Path(name),width)
    assert meter.snapshot()["normal_reserved"] == normal
    try:
        meter.charge(Path(next(iter(widths))),1)
    except ValueError as error:
        assert str(error) == "MANAGEMENT_R7_PATH_ONCE"
    else:
        raise AssertionError("same retained path counted twice")
    return meter.snapshot()


def main():
    body, refs = {}, {}
    for path, checksum in PINNED.items():
        body[path.name],refs[path.name] = pin(path,checksum)
    historical = json.loads(body["raw_lanes_and_BH.actual.json"])
    build = json.loads(body["native_same_build.actual.json"])
    protected = json.loads(body["protected_source_route.unapproved.json"])
    assert build["state"] == "PASS_FOUR_BOUND_NATIVE_BUILDS" and not protected["formal_dispatch_allowed"]
    compiled = {role:refer(row["source"]).decode() for role,row in build["builds"].items()}
    for role,row in build["builds"].items():
        assert row["exit"] == 0 and protected["selected_components"][role]["sha256"] == row["binary"]["sha256"]
    staged = {Path(row["candidate"]["path"]):row["candidate"] for row in build["staged_sources"]}

    def compiled_include(role,path):
        path = Path(path)
        assert str(path) in refer(build["builds"][role]["stdout"]).decode("utf-8")
        if path in staged:
            return refer(staged[path]).decode()
        assert path.name in refs
        return body[path.name].decode()

    root_path = CANDIDATE/"ROOT/g2_root_receipt_budget_v1.h"
    root_width = define_number(compiled_include("ROOT",root_path),"G2_ROOT_RECEIPT_CAP")
    entry_path = BASE/"G2_ENTRY_PROVIDER_MOVE_ROOT_REBIND_CANDIDATE_V1/g2_root_receipt_budget_v1.h"
    assert str(entry_path) in refer(build["builds"]["Entry"]["stdout"]).decode("utf-8")
    entry_ref = {"path":str(entry_path),"bytes":115,"sha256":"1eb34dcc84b857b5972817a2fbdefd118562bb8157a37bad778166a9803cc8d0"}
    assert define_number(refer(entry_ref).decode(),"G2_ROOT_RECEIPT_CAP")==root_width==131072
    refs["Entry_root_width"]=entry_ref
    s_width = define_number(compiled["S"],"REPORT_CAP") - 1
    claim_path = refs["g2_deferred_receipt_publication_v1.h"]["path"]
    header = compiled_include("ROOT",claim_path)
    assert header == compiled_include("S",claim_path)
    receipt_widths = {"ROOT_RECEIPT.json":root_width,"supervisor_receipt.json":s_width,
                      "ROOT_RECEIPT.json.readback.json":claim_width(header,root_width),
                      "supervisor_receipt.json.readback.json":claim_width(header,s_width)}
    assert list(receipt_widths.values()) == [131072,262143,286,286]

    issuer_source = compiled["issuer"]
    status = compiled_include("issuer",CANDIDATE/"issuer/g2_issuer_entry_status_grants_v1.h")
    core = refer(staged[CANDIDATE/"issuer/supervisor_candidate.c"]).decode()
    assert re.search(r"trace_export_prefix\s*\*\s*sizeof\(Trace\)",issuer_source)
    assert "DWORD error,read,write,transferred;uint64_t returned,before,after,object;} Trace;" in core
    issuer = {"issuer.entry.stdout.raw":define_number(core,"REPORT_CAP")+define_number(status,"G2_ISSUER_STATUS_PIPE_CAP"),
              "issuer.entry.stderr.raw":8192,
              "issuer.trace.prefix.bin":define_number(core,"TRACE_CAP")*struct.calcsize("<HBBIIII4xQQQQ")}
    assert "i?8192:G2_ISSUER_STATUS_REQUEST_CEILING" in issuer_source
    assert issuer == {"issuer.entry.stdout.raw":266240,"issuer.entry.stderr.raw":8192,"issuer.trace.prefix.bin":229376}
    keeper_names = historical["compiled_Entry_unique_lane_names"]
    entry = compiled["Entry"]
    keeper_ref = historical["actual_sources"]["keeper"]
    keeper_header = refer(keeper_ref).decode()
    assert keeper_ref["path"] in refer(build["builds"]["Entry"]["stdout"]).decode("utf-8")
    assert all(f'L"{name}"' in keeper_header for name in keeper_names)
    refs["compiled_keeper_original"] = keeper_ref
    first_pair = define_number(entry,"G2_ENTRY_ROOT_STREAM_CAP")
    assert first_pair==8192 and "8192, 8192, 0, 8192, 0, 409600" in entry
    keeper = dict(zip(keeper_names,(first_pair,first_pair,0,8192,0,409600),strict=True))

    driver_text, observer_text, manager_text = body[DRIVER.name].decode(),body[OBSERVER.name].decode(),body[MANAGER.name].decode()
    widths = {leaf:int(width) for leaf,width in re.findall(r'bound_reference\([^\r\n]*?,"?\s*"([^"]+\.json)",\s*(\d+)\)',driver_text)}
    assert widths == {"manifest.json":32768,"issuer_birth_receipt.json":8192,"execution_plan.json":32768,
                      "issuer_commit.json":8192,"independent_start_approval.json":8192}, widths
    assert 'path=self.directory/\'issuer_birth_receipt.json\'' in observer_text and "len(expected)<=8192" in observer_text
    assert "manifest_ref, birth_ref, approval_ref" in driver_text or 'commit_ref, manifest_ref, birth_ref, approval_ref' in driver_text
    assert 'record(api,DIRECTORY/\'observer.result.json\',result)' in driver_text and "len(raw)<=32768" in driver_text
    assert "obs.EventCapture(api,stdout_reader,32768" in manager_text and "obs.EventCapture(api,stderr_reader,8192)" in manager_text
    manager_lanes={"management.observer.stdout.raw":32768,"management.observer.stderr.raw":8192}
    observer_result={"observer.result.json":32768}
    assert "management.observer." in manager_text and "persist_manager_file(path,raw,report_identity=True)" in manager_text

    approved = json.loads(body["R61_CC01_DECISION_RECORD.json"])
    policy = json.loads(body["R62_PATCH_AND_STATIC_PROOF.json"])["capacity"]["profile_values"]
    a,bh = policy["proposed_A_package_envelope"],policy["other_Producer_reserve_proposal"]
    assert approved["CC01_USER_DECISION"]=="APPROVE" and a+bh==2097152
    prior_bh=historical["partial_B_H"]["plus_illustrative_full_six_lane_cap_vector"]
    selected=sum(receipt_widths.values())+sum(issuer.values())+sum(keeper.values())
    with_documents=selected+sum(widths.values())
    whole=with_documents+sum(manager_lanes.values())+sum(observer_result.values())
    assert (prior_bh,selected,with_documents,whole,bh-whole)==(1329212,1331771,1421883,1495611,-53819)

    prior_failures=json.loads(body["frontier_and_copies.actual.json"])["late_receipt_frontiers"]
    selected_frontier=next(row["checks"] for row in prior_failures if row["branch"]=="illustrative_reallocation_with_exact_stderr")
    failures=[]
    for row in selected_frontier:
        # The selected stderr replaces the prior cap instead of adding another retained file.
        raw=refer(row["stderr"])
        calculated=selected-keeper["outer_stderr.raw"]+len(raw)+row["known_mock_confirmed_P_artifact_bytes"]
        assert calculated==row["exact_stderr_named_usage_once"]+2559
        failures.append({"fixture_input_bytes":row["raw_captured_input_bytes"],"P_mock_serialized_bytes":row["known_mock_confirmed_P_artifact_bytes"],
                         "actual_historical_stderr_bytes":len(raw),"revised_selected_bytes":calculated,
                         "selected_difference":calculated-bh,"if_five_documents_at_caps_bytes":calculated+sum(widths.values())})

    result={"schema":"g2-v933-cc01-native-selected-BH-reservations/1","state":"CURRENT_NATIVE_SELECTED_BH_REBASED_AND_DOCUMENT_OVERLAP_RECONCILED",
            "sources":refs,"approved_CC01_A_package":a,"B_H_reference":bh,"candidate_native_roles":list(build["builds"]),
            "selected_receipt_caps":receipt_widths,"issuer_distinct_retention_caps":issuer,"keeper_conditional_caps":keeper,
            "five_distinct_control_document_caps":widths,"manager_observer_raw_caps":manager_lanes,"observer_result_cap":observer_result,
            "selected_native_reservation_bytes":selected,"space_after_five_document_caps":bh-with_documents,
            "selected_all_reservation_bytes":whole,"conditional_budget_proof_gap":whole-bh,
            "manager_local_reservation_control":manager_local_test(body[MANAGER.name],manager_lanes),
            "historical_late_failure_reconciliation":failures,"formal_R6_R7_approved":None,
            "actual_formal_overrun":"UNKNOWN","full_B_H":"OPEN","formal_native_starts":0,"new_role_starts":0,"protected_writes":0,
            "scope":"Selected caps and a conditional coexistence account. Current guard may refuse combinations earlier. This does not assert that caps co-occur in one real run. Remaining producers and all R6 and formal dynamic scope are open."}
    with (HERE/"selected_BH_reservation.unapproved.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,indent=2,ensure_ascii=False)
        out.write("\n")
    print(json.dumps({key:result[key] for key in ("state","selected_native_reservation_bytes","space_after_five_document_caps",
                                                 "selected_all_reservation_bytes","conditional_budget_proof_gap")}))


if __name__ == "__main__":
    main()
