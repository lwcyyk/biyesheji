"""Stage one nonformal actual 109-source native object handoff."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OLD=ROOT/"R56_ELEVATED_109_GUARD_LIVE_DIAGNOSTIC_V1"
CANDIDATE=ROOT/"R56_NATIVE_GUARD_V20_CUSTODY109_CANDIDATE_V1"
NEW=ROOT/"R56_V20_CUSTODY109_LIVE_DIAGNOSTIC_V1"
assert not NEW.exists()
readback=json.loads((ROOT/"R56_V20_CUSTODY109_GUARD_PROTECTED_READBACK_AUDIT_V1.json").read_bytes())
build=json.loads((CANDIDATE/"build_actual.json").read_bytes())
stage=json.loads((CANDIDATE/"stage_actual.json").read_bytes())
assert readback["state"]=="PASS_SCOPED_PROTECTED_COPY" and readback["sha256"]==build["binary"]["sha256"]
assert not (ROOT/"R56_W_V20_CUSTODY109_T02_T12_V1"/"outputs").exists()
source=(OLD/"supervisor.py").read_text(encoding="utf-8")


def assignment(name,expression):
    global source
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
    assert node.lineno==node.end_lineno
    lines=source.splitlines(keepends=True);lines[node.lineno-1]=name+" = "+expression+"\n";source="".join(lines)


def once(before,after):
    global source
    assert source.count(before)==1,(before[:100],source.count(before))
    source=source.replace(before,after,1)


assignment("GUARD","Path("+repr(readback["protected_path"])+")")
assignment("EXPECTED_PLAN_SHA",repr(stage["source_plan_sha256"]))
source=source.replace("R56_NATIVE_GUARD_V19_ELEVATED_109_CANDIDATE_V1","R56_NATIVE_GUARD_V20_CUSTODY109_CANDIDATE_V1")
once("r56-elevated-109-guard-live-diagnostic/1","r56-v20-custody109-live-diagnostic/1")
helpers='''
custody = {"native_calls": 0, "read_requests": 0, "live_handles": 0, "peak_handles": 0,
           "acquired": False, "copies": [], "first": [], "final": [], "closes": []}

def custody_retain(reason):
    record = {"state": "UNKNOWN_RETAINED", "reason": reason, "custody": custody,
              "guard_state": globals().get("result", {})}
    path = HERE / "custody.unknown.json"
    if not path.exists():
        with path.open("x", encoding="utf-8", newline="\\n") as stream:
            json.dump(record, stream, ensure_ascii=True, indent=2)
            stream.write("\\n"); stream.flush(); os.fsync(stream.fileno())
    print("UNKNOWN_SOURCE_CUSTODY_RETAINED:" + reason, flush=True)
    while True: time.sleep(30)

def custody_charge(request=0, cleanup=False):
    limit = 1500 if cleanup else 1200
    if custody["native_calls"] + 1 > limit or custody["read_requests"] + request > 32768:
        custody_retain("BUDGET")
    custody["native_calls"] += 1
    custody["read_requests"] += request

def custody_metadata(handle, reference):
    ident, standard, tag = FileIdInfo(), FileStandardInfo(), FileTagInfo()
    for kind, item in ((18, ident), (1, standard), (9, tag)):
        custody_charge(ctypes.sizeof(item))
        if not k.GetFileInformationByHandleEx(handle, kind, ctypes.byref(item), ctypes.sizeof(item)):
            custody_retain("METADATA_" + str(kind))
    value = {"identity": f"{ident.volume:016x}" + bytes(ident.file_id).hex(),
             "bytes": standard.length, "links": standard.links, "attributes": tag.attributes}
    if (value["identity"] != reference["identity"] or value["bytes"] != reference["bytes"]
            or standard.links < 1 or standard.delete_pending or standard.directory or tag.attributes & 0x400):
        custody_retain("SOURCE_OBJECT_MISMATCH")
    return value

def custody_acquire(process, values):
    if len(values) != 109 or len(set(values)) != 109 or any(type(value) is not int or not 0 < value < (1 << 64) - 1 for value in values):
        custody_retain("SOURCE_HANDLE_LIST")
    for index, (raw, reference) in enumerate(zip(values, held_rows)):
        target = wintypes.HANDLE()
        custody_charge()
        if not k.DuplicateHandle(int(process), raw, k.GetCurrentProcess(), ctypes.byref(target), 0, False, 2) or not target.value:
            custody_retain("DUPLICATE_OUTPUT_" + str(index))
        custody["copies"].append({"index": index, "handle": int(target.value)})
        custody["live_handles"] += 1
        custody["peak_handles"] = max(custody["peak_handles"], custody["live_handles"])
        custody["first"].append({"index": index, "path": reference["path"], **custody_metadata(target, reference)})
    custody["acquired"] = True

def custody_finish():
    if not custody["copies"]:
        result["source_custody"] = {"state": "NOT_ACQUIRED", **custody}
        return
    final = result.get("guard_final", {})
    terminals = result.get("custody_native_role_terminals", [])
    if not (result.get("guard_same_original_identity") and result.get("guard_both_streams_eof")
            and result.get("guard_original_handle_closed") and final.get("closed") == 109
            and final.get("role_process_starts") == final.get("role_results") == len(terminals)
            and all(item.get("stdout_eof") and item.get("stderr_eof")
                    and int(item.get("exited", "0")) > int(item.get("created", "0")) > 0 for item in terminals)):
        custody_retain("CHILD_TERMINALS_UNCONFIRMED")
    for item in custody["copies"]:
        index = item["index"]
        found = custody_metadata(item["handle"], held_rows[index])
        if found != {key: custody["first"][index][key] for key in ("identity", "bytes", "links", "attributes")}:
            custody_retain("FINAL_SOURCE_CHANGE_" + str(index))
        custody["final"].append({"index": index, "path": held_rows[index]["path"], **found})
    before = {"schema": "r56-custody109-before-release/1", "state": "TERMINALS_AND_METADATA_CONFIRMED",
              "guard_terminal": result.get("guard_terminal"), "roles": terminals,
              "first": custody["first"], "final": custody["final"],
              "native_calls_before_close": custody["native_calls"], "read_requests": custody["read_requests"]}
    body = (json.dumps(before, ensure_ascii=True, indent=2) + "\\n").encode()
    custody["before_release_record"] = save_raw("custody.before_release.json", body)
    while custody["copies"]:
        item = custody["copies"][-1]
        custody_charge(cleanup=True)
        if not k.CloseHandle(item["handle"]):
            custody["closes"].append({"index": item["index"], "returned": False, "error": ctypes.get_last_error()})
            custody_retain("SOURCE_CLOSE_" + str(item["index"]))
        custody["closes"].append({"index": item["index"], "returned": True})
        custody["copies"].pop(); custody["live_handles"] -= 1
    result["source_custody"] = {"state": "SOURCE_DUPLICATES_RELEASED_AFTER_KNOWN_ROLE_TERMINALS", **custody}

'''
once('pin_cost = {"calls": 0, "read_requests": 0}',helpers+'pin_cost = {"calls": 0, "read_requests": 0}')
once('    sections = ready_object.get("sections", [])','    sections = ready_object.get("sections", [])\n    source_handles = ready_object.get("source_handles", [])')
once('    event("GUARDS_HELD", verified=109, sections=20)',
     '    event("GUARDS_HELD", verified=109, sections=20)\n    custody_acquire(guard_handle, source_handles)\n    event("SOURCE_CUSTODY_ACQUIRED", count=custody["live_handles"])')
once('            native_roles = [m for m in messages if m.get("phase") == "ROLE_RESULT"]',
     '            native_roles = [m for m in messages if m.get("phase") == "ROLE_RESULT"]\n            result["custody_native_role_terminals"] = [{key: value for key, value in item.items() if key not in ("stdout_b64", "stderr_b64")} for item in native_roles]')
once('    result["self_pin_cost"] = pin_cost','    custody_finish()\n    result["self_pin_cost"] = pin_cost')
once('            and result["duplicate_calls"] == result["duplicate_closes"] == 0):',
     '            and result["duplicate_calls"] == result["duplicate_closes"] == 0\n            and result.get("source_custody", {}).get("live_handles") == 0\n            and len(result.get("source_custody", {}).get("closes", [])) == 109):')
ast.parse(source)
meta={"protected_binary_path":readback["protected_path"],"protected_binary_identity":readback["identity"],
      "binary_bytes":readback["bytes"],"binary_sha256":readback["sha256"],
      "child_payload_sha256":build["inputs"]["child_payload.py.txt"]["sha256"],
      "held_rows_sha256":build["inputs"]["held_rows.json"]["sha256"],
      "scope":"protected V20 guard with actual observer source-handle copies; nonformal direct roles"}
NEW.mkdir()
for name,raw in (("supervisor.py",source.encode()),("build_actual.json",(json.dumps(meta,indent=2)+"\n").encode()),
                 ("launch.py",(OLD/"launch.py").read_bytes())):
    with (NEW/name).open("xb") as stream:stream.write(raw)
record={"schema":"r56-v20-custody109-live-stage/1","state":"STAGED_NOT_EXECUTED",
        "supervisor_sha256":hashlib.sha256(source.encode()).hexdigest(),
        "protected_guard_sha256":readback["sha256"],"protected_guard_identity":readback["identity"],
        "source_count":109,"observer_source_copies":109,"normal_native_calls_candidate":872,
        "normal_metadata_request_bytes_candidate":12208,"observer_copy_handle_peak_candidate":109,
        "unknown_terminals_or_duplicate_output":"RETAIN_COPIES_NO_RETRY","formal_authority":False,
        "formal_native_starts":0,"prior_unknown_retried":False}
with (NEW/"stage_actual.json").open("x",encoding="utf-8") as stream:json.dump(record,stream,indent=2);stream.write("\n")
print(json.dumps({"state":record["state"],"supervisor_sha256":record["supervisor_sha256"],"candidate_calls":872}))
