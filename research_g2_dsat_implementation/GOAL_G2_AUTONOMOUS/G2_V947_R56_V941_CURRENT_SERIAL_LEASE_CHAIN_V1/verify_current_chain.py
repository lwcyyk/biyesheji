"""Independently check one completed ordinary same-W fixture and retain its exact streams."""

import base64
from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
ROLES=("ROOT","H","L","W")


def pin(path,expected):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==expected,path
    return raw,{"path":str(path),"bytes":len(raw),"sha256":expected}


def doc(path,expected):
    raw,ref=pin(path,expected)
    return json.loads(raw),ref


def save(path,raw):
    with path.open("xb") as out:
        assert out.write(raw)==len(raw)
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def main():
    result,result_ref=doc(HERE/"nested_chain.actual.json","61634cce7f5f4f7e5c3e4c9c2fcbb3f9d56a60cee629ed9da8b7ea8238a7b722")
    frozen,frozen_ref=doc(HERE/"fixture.frozen.json","a56577b928a8824f627e4c246889502341fe8932a90fff1be9dd86fd2c8bc43b")
    assert result["state"]=="PASS_ORDINARY_AUTHORIZED_FOUR_LEVEL_CHAIN_FULL_SAME_W" and result["formal_starts"]==0
    assert result["ordinary_fixture_starts"]==4 and result["protected_writes"]==0 and result["automatic_retries"]==0
    assert frozen["max_ordinary_roles"]==4 and not (HERE/"fixture.stopped.actual.json").exists()
    flags=result["W_component"]
    assert result["authenticated_child_edges"]==3 and flags["full_runtime_sources_held_until_all_terminals"]==106
    assert result["all_issuer_relay_capabilities_and_listeners_closed"]
    capture,event_ref=pin(HERE/"fixture.events.jsonl","8a72443dbb976fe037f3679eabf992bdf02423cb411c86950fe25e78d1e9f7b1")
    events=[json.loads(line) for line in capture.splitlines()]
    created=[ev["detail"] for ev in events if ev["phase"]=="ORDINARY_CREATE_RETURNED"]
    assert [row["role"] for row in created]==list(ROLES)
    lane_bytes={}
    originals={}
    for index,role in enumerate(ROLES):
        actual=result["roles"][role]
        born=actual["connected"]["birth"]
        ended=actual["original_end"]
        terminal=ended["terminal"]
        assert born["pid"]==created[index]["pid"]==terminal["pid"] and str(born["created"])==str(terminal["created"])
        assert int(terminal["exited"])>int(terminal["created"]) and ended["exit_code"]==0 and ended["original_closed"]
        if index:
            assert created[index]["parent_pid"]==created[index-1]["pid"]
        streams=actual["streams"]
        both={lane:base64.b64decode(streams[lane+"_b64"],validate=True) for lane in ("stdout","stderr")}
        assert streams["stdout_EOF"] and streams["stderr_EOF"] and not both["stderr"]
        assert json.loads(both["stdout"])==actual["role_receipt"]
        assert actual["role_receipt"]["prefix"]["formal_gate_open"] is False
        assert actual["role_receipt"]["prefix"]["formal_role_main_called"] is False
        lane_bytes[role]=both
        originals[role]={"pid":terminal["pid"],"created":terminal["created"],"exited":terminal["exited"],
                         "exit_code":0,"stdout_EOF":True,"stderr_EOF":True,"original_closed":True}
    assert max(int(row["created"]) for row in originals.values())<min(int(row["exited"]) for row in originals.values())
    w=result["roles"]["W"]["role_receipt"]
    work=w["workload"]
    expected,previous=doc(BASE/"G2_V825_R56_CHAIN_ISSUER_ABI_REBIND_V1/nested_chain.actual.json",
                          "e6e8afc44c7ea76e98ddebd4b961924bf7a167a382f1906abe50b71dfee0be11")
    assert expected["roles"]["W"]["role_receipt"]["workload"]["variants"]==work["variants"]
    witness=work["witness"]
    path=Path(witness["path"])
    assert path==HERE/"outputs/LOCAL_CONTROL_FLOW_WITNESS.jsonl"
    raw,w_ref=pin(path,"fe2856085951834112694346c0e7126fbedbedea2dc1e6a0930b0a9207c293c6")
    assert w_ref==witness
    records=[json.loads(line) for line in raw.splitlines()]
    assert len(records)==20 and [row["variant_id"] for row in records]==work["variants"]
    assert len({v.split("/",1)[0] for v in work["variants"]})==14
    assert all(row["result"]["status"]=="PASS" and row["witness"]["observation_complete"] for row in records)
    assert work["budget"]["faults"]==37 and work["budget"]["callbacks"]==66
    catalogue,cat=doc(BASE/"G2_V942_R56_V941_CURRENT_RUNTIME_SOURCE_WINDOW_V1/runtime_catalogue.actual.json",
                       "45be4d407f1f352160b261eda6bb7d27a21628631e7b7ef6ab7ed02d05047f87")
    expected_rows={row["path"].casefold():row for row in catalogue["source_rows"]}
    shared={path.casefold() for path in catalogue["proposed_shared_image_rows"]}
    actual_images=w["image_proof"]["matched"]
    assert len(actual_images)==17 and {row["path"].casefold() for row in actual_images}==shared
    for row in actual_images:
        assert row["identity"]==expected_rows[row["path"].casefold()]["identity"]
    assert w["image_proof"]["all_leases_closed"] and w["image_proof"]["acquired_leases"]==17
    holds={row["module"]:row for row in flags["T01_holder"]}
    t01=work["t01"]
    for module,row in t01["consumed"].items():
        assert all(row[key]==holds[module][key] for key in ("path","identity","bytes","sha256")) and row["source_closed"]
    assert len(t01["consumed"])==4
    ext={row["path"]:row for row in t01["extension_images"]["rows"]}
    for module in ("_bz2","_lzma"):
        read=ext[holds[module]["path"]]
        assert read["identity"]==holds[module]["identity"] and read["same_ntstatus"]==0 and read["unmap_returned"]
    leases=flags["lease_window"]["channel"]
    assert leases["window"]["completed"]==17 and leases["window"]["outstanding"] is None
    assert leases["final_release_attempted"] and leases["final_release_returned"]
    archive=HERE/"raw_streams"
    archive.mkdir()
    for role, streams in lane_bytes.items():
        originals[role]["stream_artifacts"]={name:save(archive/(role+"."+name+".raw"),body) for name,body in streams.items()}
    report={"schema":"g2-v947-ordinary-same-W-acceptance/1","state":"PASS_CURRENT_V941_ORDINARY_SAME_W_AND_ORIGINAL_TERMINALS",
            "source_result":result_ref,"frozen":frozen_ref,"events":event_ref,"prior_roster":previous,
            "current_catalogue":cat,"W_witness":w_ref,"template_count":14,"variant_count":20,"fault_arms":37,"callbacks":66,
            "current_originals_held":106,"serial_image_leases_closed":17,"issuer_final_release_same_attempt":True,
            "T01_consumed_python_sources":4,"T01_same_backing_extensions":2,"original_roles":originals,
            "read_scope":{"source_original_body_and_EOF":flags["lease_window"]["source_body_and_EOF_requested"],
                          "loader_prefix_requested":result["loader_prefix_requested_bytes"],
                          "W_images_named_metadata_requested":w["image_proof"]["named_native_metadata_requests"]},
            "ordinary_role_starts":4,"formal_R56_starts":0,"formal_native_starts":0,"formal_loader_enabled":False,
            "formal_acceptance":False,"protected_writes":0}
    out=save(HERE/"independent_acceptance.actual.json",(json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode())
    print(json.dumps({"state":report["state"],"variants":20,"raw_lanes":8,"receipt":out},ensure_ascii=False))


if __name__=="__main__":
    main()
