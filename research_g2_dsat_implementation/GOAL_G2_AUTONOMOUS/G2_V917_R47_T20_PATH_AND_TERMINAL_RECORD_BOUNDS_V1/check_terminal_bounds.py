"""Recompute R845 T20 readback and its bounded witness records."""

import ast
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
R849 = BASE.parent / "2026-12-08_r849"
U128 = (1 << 128) - 1


def pin(path, checksum, width=None):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    assert len(raw) <= 262144 and (width is None or len(raw) == width)
    assert sha256(raw).hexdigest() == checksum, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": checksum}


def pinned(row):
    return pin(Path(row["path"]), row["sha256"], row["bytes"])[0]


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("utf-8")


def witness_width(stage, value, maximum_seq):
    return len(canonical({"schema":"r45-supervisor-witness/1","seq":maximum_seq,"previous_sha256":"0"*64,
                          "stage":stage,"value":value,"sha256":"0"*64})) + 1


def definition(tree, kind, name):
    return next(node for node in tree.body if isinstance(node, kind) and node.name == name)


def constant(tree, name):
    node = next(item for item in tree.body if isinstance(item,ast.Assign) and
                any(isinstance(key,ast.Name) and key.id == name for key in item.targets))
    return ast.literal_eval(node.value)


def model_path(path, files):
    visits = 1 + len(PureWindowsPath(path).parents)
    calls = files * (3 * visits + 9)
    return {"path":str(path),"components_including_leaf_and_drive":visits,"file_calls_upper":calls,
            "readback_qpc_upper":calls+1,"ordinary_headroom_if_call_limit_is_exact":calls+8}


def source_check(raw):
    text, tree = raw.decode(), ast.parse(raw)
    paths = definition(tree,ast.FunctionDef,"checked_path")
    sites = {node.args[0].value for node in ast.walk(paths) if isinstance(node,ast.Call)
             and isinstance(node.func,ast.Name) and node.func.id == "metadata"
             and isinstance(node.args[0],ast.Constant)}
    assert sites == {"path.exists","path.lstat","path.is_symlink","path.is_file","path.stat_identity"}
    assert "reversed((path, *path.parents))" in ast.get_source_segment(text,paths)
    reader = ast.get_source_segment(text,definition(tree,ast.FunctionDef,"t20_readback_file"))
    calls = ("'leaf.lstat'","'file.fstat.before'","'file.body'","'file.eof'","'file.fstat.after'")
    assert all(reader.count(key) == 1 for key in calls)
    assert reader.count("meter.open_file(path)") == 1 and reader.count("meter.close_file()") == 2
    assert "except BaseException:" in reader and "meter.admit()" in reader and "return data, identity[:2]" in reader
    budget = ast.get_source_segment(text,definition(tree,ast.ClassDef,"T20ReadbackBudget"))
    assert "if not closing:\n            self.admit()" in budget and "T20_READBACK_CLOSE_ALREADY_ISSUED" in budget
    end = ast.get_source_segment(text,definition(tree,ast.FunctionDef,"read_t20_terminal_evidence"))
    assert "len(state_bytes)+sum(row['bytes'] for row in files.values())<=T20_TERMINAL_STATE_CAP" in end
    assert "'file_index':str(key[1])" in end and "'state_witness_file_index':str(state_identity[1])" in end
    assert "policy[\"_t20_driver_output_root\"]=child[\"output_root\"]" in text
    return tree


def main():
    refs = {}
    repo = BASE.parent / "2026-12-08_r849"
    supervisor = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r845.py")
    source, refs["supervisor"] = pin(supervisor,"b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931")
    raw_policy, refs["draft_policy"] = pin(repo/"supervisor.policy.unapproved.json",
                                           "7c319682a647cb67eb079a725ae60945fb6662ade3308c4fe079e81a2fb7a63c")
    policy = json.loads(raw_policy)
    assert policy["approved"] is policy["execution_authorized"] is False and policy["t20_parent_readback_limits"] is None
    lock_ref = policy["driver_execution_lock"]
    lock = json.loads(pinned(lock_ref))
    refs["draft_driver_lock"] = lock_ref
    assert PureWindowsPath(lock["output_root"]) == PureWindowsPath(str(repo)) / "verification_runs" / "poison28_001"
    tree = source_check(source)
    state_cap = constant(tree,"T20_TERMINAL_STATE_CAP")
    variants = constant(tree,"T20_TERMINAL_TAGS")
    phases = constant(tree,"T20_TERMINAL_PHASES")
    evidence_cap = constant(tree,"EVIDENCE_BYTES")
    assert state_cap == 131072 and len(variants) == 2 and len(phases) == 4
    phase_source = ast.get_source_segment(source.decode(),definition(tree,ast.FunctionDef,"t20_phase_cap"))
    assert "49152 if variant == 'V01' else 24576" in phase_source
    assert "{'SETUP':3072,'PRIMARY':6144,'CLEANUP':2048}" in phase_source
    driver = constant(tree,"DRIVER_SHA")
    argv = [policy["python_path"],"-I","-S","-B","-X","utf8",policy["driver_path"],"--execution-lock",lock_ref["path"]]
    assert len(driver) == 64 and policy["child_argv"] == argv

    v856, refs["V856"] = pin(BASE/"G2_V856_PARTIAL_ACCEPTANCE_V1.json",
                            "f1bcc73018480f336354e357c0098dea2d8c8e69da1b74c934a51c8eb99f5e0a")
    actual = json.loads(v856)["evidence"]
    witness = pinned(actual["supervisor_witness"])
    refs["V856_witness"] = actual["supervisor_witness"]
    phases_actual = [line for line in witness.splitlines(keepends=True) if json.loads(line)["stage"] == "T20_PHASE_READBACK"]
    assert len(phases_actual) == 1
    phase_row = json.loads(phases_actual[0])
    assert canonical(phase_row) + b"\n" == phases_actual[0] and len(phases_actual[0]) == 1738
    historical_raw, refs["V702"] = pin(BASE/"G2_V702_R47_T20_TERMINAL_ADMISSION_ACTUAL_V1.json",
                                      "c72eeea5223309717653c48ef5ae2411adb25075deb2efdabd31f5e48f610fc8")
    historical = json.loads(historical_raw)
    files = 1 + len(variants) * len(phases)
    model = model_path(actual["model_full_witness"]["path"], files)
    draft = model_path(PureWindowsPath(lock["output_root"]) / "STATE_WITNESS.json", files)
    assert draft["file_calls_upper"] == historical["fixed_cap_terms"]["reader_file_attempts"] == 270
    assert model["file_calls_upper"] == phase_row["value"]["file_io_calls"] == 297
    assert model["readback_qpc_upper"] == 298 and draft["readback_qpc_upper"] == 271
    read_cap = state_cap + files
    assert read_cap == 131081 and phase_row["value"]["read_requested_bytes"] <= read_cap

    widths = {"SETUP": 3072, "PRIMARY": 6144, "CLEANUP": 2048}
    payload = {f"T20_{v}_{name}.json": {
        "bytes": (49152 if v == "V01" else 24576) if name == "RECOVERY" else widths[name],
        "sha256": "0"*64, "file_index": str(U128), "events": 512 if name == "RECOVERY" else 64}
        for v in variants for name in phases}
    terminal = {"state":"ALL_EIGHT_T20_PHASE_FILES_READ_BACK","state_witness_sha256":"0"*64,
                "state_witness_file_index":str(U128),"files":payload,
                "file_io_calls":draft["file_calls_upper"],"read_requested_bytes":read_cap}
    max_seq = evidence_cap + 1
    launch = {"executable":policy["python_path"],"argv":policy["child_argv"],"launches":1}
    suspension = {"child_pid":(1<<32)-1,"child_creation_time":(1<<64)-1,
                  "job_identity":"private creation-time job bound to this invocation","membership_confirmed":False}
    maxima = {name:witness_width(name,value,max_seq) for name,value in
              (("LAUNCH_INTENT",launch),("CHILD_SUSPENDED",suspension),("T20_PHASE_READBACK",terminal))}
    assert maxima["T20_PHASE_READBACK"] >= len(phases_actual[0])

    r916, refs["V916"] = pin(BASE/"G2_V916_R47_LOOP_AND_TERMINAL_WITNESS_ENVELOPE_V1/loop_terminal_envelope.unapproved.json",
                            "35add50f4f2ff80eaff7729d9b68fe9c6efcd31fc825062adb5016d613f03ca6")
    previous = json.loads(r916)
    remaining = {}
    for branch, record in previous["branches"].items():
        other = maxima["LAUNCH_INTENT"] + maxima["CHILD_SUSPENDED"]
        if branch == "MEMORY_CONFIRMED":
            other += maxima["T20_PHASE_READBACK"]
        remaining[branch] = previous["nonfinal_fixture_cap"] - record["raw_and_sample_upper_bytes"] - other
    result = {"schema":"g2-v917-r47-path-bound-t20-and-nonfinal-fields/1",
              "state":"R47_PATH_BOUND_T20_LIMITS_RECONCILED_UNAPPROVED","sources":refs,
              "V856_model":{**model,"actual_file_calls":phase_row["value"]["file_io_calls"],
                              "actual_T20_record_bytes":len(phases_actual[0])},
              "R849_draft":draft,"nominated_T20_parent_calls":None,
              "T20_read_requested_upper_bytes":read_cap,"fixed_draft_nonfinal_record_widths_upper":maxima,
              "conditional_ADMITTED_room_by_branch":remaining,"conditional_ADMITTED_room_min":min(remaining.values()),
              "formal_R2_and_R7_approved":False,"new_role_starts":0,
              "scope":"R849 draft paths and V916 fixture parameters. T20 record sizing assumes a 128-bit file index. No formal dispatch, final receipt cap or full archive upper inferred."}
    with (HERE / "t20_and_terminal_bounds.unapproved.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(json.dumps({key:result[key] for key in ("state","R849_draft","V856_model","fixed_draft_nonfinal_record_widths_upper",
                                                "conditional_ADMITTED_room_min")}))


if __name__ == "__main__":
    main()
