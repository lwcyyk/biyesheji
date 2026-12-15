"""Measure only the R997 unsigned rejection and the explicit read cost of known inputs."""
import ast
from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def check(ok, label):
    if not ok:
        raise ValueError(label)


def info(p, data):
    return {"path": str(p), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def read(row):
    p = Path(row["path"])
    data = p.read_bytes()
    check(len(data) == row["bytes"] and sha256(data).hexdigest() == row["sha256"], p.name)
    return data


def save(name, obj):
    p = HERE / name
    data = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with p.open("xb") as stream:
        check(stream.write(data) == len(data), name)
        stream.flush()
        os.fsync(stream.fileno())
    check(p.read_bytes() == data, "READBACK")
    return info(p, data)


def load_reader(row):
    # All process, Job and execution functions are outside this read-only subset.
    tree = ast.parse(read(row), filename=row["path"])
    wanted = {"AdmissionError", "require", "ExplicitIO", "checked_path", "system_file_identity",
              "PolicyValidator", "positive_int", "canonical"}
    selected = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.Assign)) and node.lineno < 89:
            selected.append(node)
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in wanted:
            selected.append(node)
    check({n.name for n in selected if hasattr(n, "name")} == wanted, "READ_ONLY_SOURCE_SET")
    scope = {"__name__": "_r997_input_reader", "__file__": row["path"]}
    exec(compile(ast.Module(body=selected, type_ignores=[]), row["path"], "exec"), scope)
    return scope


def read_summary(reader):
    meter = reader.io.snapshot(pre_qpc=True)["totals"]
    check(meter["write_requested"] == meter["write_accepted"] == meter["failures"] == 0, "READ_SCOPE")
    check(all(row["close_status"] == "RETURNED_SUCCESS" for row in reader.source_reads), "SOURCE_CLOSE")
    return {key: meter[key] for key in ("read_requested", "read_returned", "metadata_attempts", "attempts", "files_opened")}


def check_pair(scope, policy_ref):
    reader = scope["PolicyValidator"]()
    policy = reader.document(policy_ref)
    runtime = reader.document(policy["runtime_origin_lock"])
    result = read_summary(reader)
    check(all(r["hash_complete"] and r["eof"] and r["metadata_matched"] for r in reader.source_reads), "CONTROL_IO")
    check(result["read_requested"] == policy_ref["bytes"] + policy["runtime_origin_lock"]["bytes"] + 4, "EOF_CHARGE")
    return result, runtime


def main():
    p = ROOT / "G2_V1162_R47_CURRENT_ORIGIN_POLICY_BINDING_V1/binding.actual.json"
    raw = p.read_bytes()
    check(sha256(raw).hexdigest() == "f03756cf78d05352427013759937e739e38f056e04a2ea48ccd0444a0b286056", "V1162")
    binding = json.loads(raw)
    scope = load_reader(binding["physical_supervisor"])
    policy = json.loads(read(binding["new_draft"]))
    child = json.loads(read(policy["driver_execution_lock"]))
    check(policy["execution_authorized"] is policy["approved"] is child["approved"] is False, "UNSIGNED_ONLY")
    check(all(r["approved_maximum"] is None for r in policy["resources"]), "LIMITS_PENDING")
    check(not Path(policy["output_root"]).exists() and not Path(child["output_root"]).parent.exists(), "UNCLAIMED")
    intent = save("read_cost.intent.json", {
        "scope": "One unsigned read-only admission check and separate input read samples. No job or child.",
        "source": info(Path(__file__), Path(__file__).read_bytes()), "binding": info(p, raw),
        "formal_R47_starts": 0, "automatic_retries": 0,
    })
    result = {"schema": "g2-v1163-r997-current-input-read-cost/1", "intent": intent,
              "formal_R47_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
              "formal_dispatch_allowed": False, "formal_approved_resources": None, "actual_formal_overrun": "UNKNOWN",
              "protected_writes": 0, "automatic_retries": 0, "role_starts": 0}
    stage = "unsigned_admission"
    try:
        gate = scope["PolicyValidator"]()
        try:
            gate.validate(Path(binding["new_draft"]["path"]))
        except scope["AdmissionError"] as exc:
            check(str(exc) == "RESOURCE_LIMIT_NOT_APPROVED", "UNEXPECTED_GATE:" + str(exc))
            result["current_first_refusal"] = str(exc)
        else:
            raise ValueError("UNSIGNED_POLICY_ADMITTED")
        result["unsigned_admission_only"] = read_summary(gate)
        check(len(gate.source_reads) == 1 and gate.source_reads[0]["sha256"] == binding["new_draft"]["sha256"],
              "ONLY_POLICY_EXPECTED")

        stage = "paired_control_reads"
        old, earlier = check_pair(scope, binding["historical_policy"])
        current, runtime = check_pair(scope, binding["new_draft"])
        check(earlier["files"] == runtime["files"], "ROSTER_CHANGED")
        check(runtime["supervisor_sha256"] == policy["supervisor_sha256"], "SUPERVISOR_BINDING")
        result["control_pair"] = {"previous": old, "current": current,
                                  "changes": {k: current[k] - old[k] for k in current}}
        check(current["read_requested"] - old["read_requested"] == 598, "READ_DELTA")

        stage = "runtime_read_sample"
        runtime_reader = scope["PolicyValidator"]()
        for row in runtime["files"]:
            runtime_reader.verify_source_file(row["path"], row["sha256"], row["bytes"])
        actual = read_summary(runtime_reader)
        check(len(runtime_reader.source_reads) == 152, "RUNTIME_FILES")
        check(all(r["hash_complete"] and r["eof"] and r["metadata_matched"] for r in runtime_reader.source_reads),
              "RUNTIME_READBACK")
        system = scope["SYSTEM_RUNTIME_IMAGES"]
        widths = [row["bytes"] for row in runtime["files"]]
        native_count = sum(Path(row["path"]) in system for row in runtime["files"])
        check(native_count == 22, "SYSTEM_ORIGINALS")
        body = sum(widths)
        sentinel = sum(1 + (size % 65536 != 0) for size in widths)
        check(actual["read_requested"] == body + sentinel + 96 * native_count, "READ_TARIFF")
        check(actual["read_returned"] == body + 96 * native_count, "RETURN_TARIFF")
        result["runtime"] = {"explicit_IO": actual, "bodies": body, "EOF_and_non_aligned_extra": sentinel,
                             "system_metadata_requested": native_count * 96, "system_count": native_count,
                             "files": len(widths), "source_rows": runtime_reader.source_reads}

        stage = "fixed_inputs_and_separate_supervisor"
        fixed = scope["PolicyValidator"]()
        for path, expected in ((scope["RUNNER"], scope["RUNNER_SHA"]), (scope["DRIVER"], scope["DRIVER_SHA"]),
                               (scope["PYTHON"], policy["python_sha256"])):
            fixed.read(path, expected)
        fixed.read_pe_header()
        fixed.read(scope["SUPERVISOR"], policy["supervisor_sha256"])
        manifest = json.loads(fixed.read(scope["MANIFEST"], scope["MANIFEST_SHA"]))
        check([row["test_id"] for row in manifest["rows"]] == policy["test_ids"], "TEST_ORDER")
        locked = fixed.document(policy["driver_execution_lock"])
        check(locked == child and len(locked["input_pins"]) == 8, "LOCKED_INPUTS")
        for path, expected in locked["input_pins"].items():
            fixed.read(path, expected)
        fixed_cost = read_summary(fixed)
        result["other_control_read_calls"] = {"explicit_IO": fixed_cost, "source_rows": fixed.source_reads}
        result["selected_input_cost"] = {k: current[k] + actual[k] + fixed_cost[k] for k in current}
        check(not Path(policy["output_root"]).exists() and not Path(child["output_root"]).parent.exists(), "OUTPUT_SCOPE")
        result["state"] = "PASS_R997_UNSIGNED_FIRST_REFUSAL_AND_THREE_SEPARATE_INPUT_READ_SAMPLES"
        result["scope"] = ("The unsigned validation stopped after the policy. Selected input costs sum separate control, runtime "
                           "and fixed-input samples under the current R997 reader. The rejected policy read is not added again. "
                           "Repeated explicit reads of the same file at different reader sites are charged per invocation.")
        result["open_terms"] = ["Final policy, execution lock and runtime catalogue widths after real approval",
                                "Independent approval, resource and evidence certificates and child approval response",
                                "Additional path checks, preflight clock, implicit I/O and full failure/cleanup coverage"]
    except Exception as exc:
        result.update(state="UNKNOWN_NO_RETRY", issue={"stage": stage, "type": type(exc).__name__, "message": str(exc)[:200]})
    record = save("read_cost.actual.json", result)
    print(json.dumps({"receipt": record, "state": result["state"], "issue": result.get("issue"),
                      "policy": result.get("unsigned_admission_only"), "pair": result.get("control_pair"),
                      "runtime": result.get("runtime", {}).get("explicit_IO"), "selected": result.get("selected_input_cost")}))
    return 0 if result["state"].startswith("PASS") else 2


if __name__ == "__main__":
    raise SystemExit(main())
