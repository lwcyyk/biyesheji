"""Reconcile selected V891 pre-create read charges without running a role."""

import ast
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
from threading import Lock
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FLOOR = BASE / "G2_V906_NATIVE_MANAGER_READ_FLOOR_V1/manager_read_floor.unapproved.json"


def pinned(path, expected):
    payload = Path(path).read_bytes()
    assert sha256(payload).hexdigest() == expected, path
    return payload, {"path": str(path), "bytes": len(payload), "sha256": expected}


def node_at(nodes, kind, name):
    item, = (item for item in nodes if isinstance(item, kind) and item.name == name)
    return item


def assignment(nodes, name):
    item, = (item for item in nodes if isinstance(item, ast.Assign) and
             any(isinstance(target, ast.Name) and target.id == name for target in item.targets))
    return item


def calls(node, func):
    return [item for item in ast.walk(node) if isinstance(item, ast.Call) and ast.unparse(item.func) == func]


def keyword(call, name, default=None):
    return next((ast.unparse(item.value) for item in call.keywords if item.arg == name), default)


def shaped_charges(method, locals_to_values):
    return [(ast.literal_eval(call.args[0]), locals_to_values[keyword(call, "read", "0")],
             int(keyword(call, "calls", "1"))) for call in calls(method, "self.budget.charge")]


class LimitRefusal(Exception):
    pass


def check_meter(charge, cap, events):
    budget = SimpleNamespace(_lock=Lock(), role="manager", cleanup=False, work_until_ns=10, tail_until_ns=11,
                             limits={"R2":{"owners":{"manager":{"work_calls":5050,"work_read_bytes":cap,
                                     "write_bytes":0}}}, "R6":{"write_bytes":0}},
                             calls=0, read_requests=0, write_requests=0, tail_write_requests=0, events=[])
    for tag, width, weight in events:
        try:
            charge(budget, tag, read=width, calls=weight)
        except LimitRefusal as exc:
            return {"issue": str(exc), "first_refused_operation": tag, "first_refused_read_bytes": width,
                    "charged_read_bytes": budget.read_requests, "charged_calls": budget.calls}
    return {"issue": None, "charged_read_bytes": budget.read_requests, "charged_calls": budget.calls}


def require(condition, issue):
    if not condition:
        raise LimitRefusal(issue)


def stats(events):
    return {"read_requests": sum(width for _, width, _ in events),
            "calls": sum(weight for _, _, weight in events)}


def main():
    floor_bytes, floor_ref = pinned(FLOOR, "ba489b15c9553431d4d19ae7a1036661c2c255c5d0ed78f25bb9205de68332d3")
    floor = json.loads(floor_bytes)
    inputs = {}
    for name, ref in floor["sources"].items():
        raw, actual_ref = pinned(ref["path"], ref["sha256"])
        assert actual_ref == ref
        inputs[name] = raw

    draft = json.loads(inputs["draft"])
    measured = json.loads(inputs["existing_ordinary_source_window"])
    assert not draft["dispatch_enabled"] and draft["manager_limits"] is None
    assert all(value is None for value in draft["formal_approved_resources"].values())
    manager = ast.parse(inputs["manager"])
    sdk = ast.parse(inputs["sdk_defaults"])
    method = lambda name: node_at(manager.body, ast.FunctionDef, name)
    budget = node_at(sdk.body, ast.ClassDef, "Budget")
    win32 = node_at(sdk.body, ast.ClassDef, "Win32")
    charge = node_at(budget.body, ast.FunctionDef, "charge")
    standard = node_at(sdk.body, ast.ClassDef, "FileStandardInfo")
    env = {"ctypes": ctypes, "wintypes": wintypes, "need": require, "moment_ns": lambda: 1}
    exec(compile(ast.Module(body=[standard, charge], type_ignores=[]), "<V926 SDK metering only>", "exec"), env)
    standard_size = ctypes.sizeof(env["FileStandardInfo"])
    assert standard_size == 24

    fields = {"0": 0, "24": 24, "8": 8, "1024": 1024, "ctypes.sizeof(standard)": standard_size,
              "len(body)": 4096, "len(privileges)": 1024}
    sdk_function = lambda name: node_at(win32.body, ast.FunctionDef, name)
    identity = shaped_charges(sdk_function("identity"), fields)
    final_identity = shaped_charges(sdk_function("source_end_identity"), fields)
    descriptor = shaped_charges(sdk_function("descriptor"), fields)
    access = shaped_charges(sdk_function("allowed_mask"), fields)
    assert stats(identity) == {"read_requests": 1080, "calls": 4}
    assert stats(final_identity) == {"read_requests": 48, "calls": 2}
    assert stats(descriptor + access) == {"read_requests": 5120, "calls": 6}
    assert len(calls(sdk_function("open"), "self.CreateFileW")) == 1
    assert len(calls(sdk_function("read"), "self.ReadFile")) == 1
    pinned_read = method("pinned_bootstrap_original")
    assert [ast.unparse(call.args[1]) for call in calls(pinned_read, "api.read")] == ["size + 1"]
    assert len(calls(pinned_read, "api.source_end_identity")) == 1
    seek = shaped_charges(pinned_read, fields)
    if not seek:
        seek = [(ast.literal_eval(call.args[0]), 0, int(keyword(call, "calls", "1")))
                for call in calls(pinned_read, "api.budget.charge")]
    assert stats(seek) == {"read_requests": 0, "calls": 3}

    source_reader = method("pin_source")
    assert {ast.unparse(node.args[1]) for node in calls(source_reader, "api.read")} == {"count", "1"}
    assert len(calls(source_reader, "api.identity")) == len(calls(source_reader, "api.source_end_identity")) == 1
    runtime_reader = method("pin_runtime_sources")
    assert len(calls(runtime_reader, "pin_source")) == len(calls(runtime_reader, "require_codec_descriptor")) == 1
    positive = method("run_positive_manager")
    assert (calls(positive, "pin_runtime_sources")[0].lineno < calls(positive, "pin_bootstrap_inputs")[0].lineno
            < calls(positive, "api.create_directory")[0].lineno)
    assert len(calls(method("pin_bootstrap_inputs"), "pinned_bootstrap_original")) == 2

    codec = {PureWindowsPath(row["path"]) for row in draft["command_codec_objects"] + draft["protected_role_objects"]}
    paths = [PureWindowsPath(row["path"]) for row in draft["runtime_sources"]]
    assert len(set(paths)) == len(paths) == 167 and len(codec) == 8 and codec <= set(paths)
    assert PureWindowsPath(draft["driver"]["path"]) not in paths
    parents = set(PureWindowsPath(str(BASE / "G2_NATIVE_FORMAL_ATTEMPT_000000")).parents)
    initial_count = len(parents)
    opening = [("CreateFileW", 0, 1)]
    runtime = (opening + identity) * initial_count
    chunk = ast.literal_eval(assignment(manager.body, "SOURCE_READ_CHUNK").value)
    assert chunk == 65536
    for row, path in zip(draft["runtime_sources"], paths, strict=True):
        size = row["bytes"]
        reads = [("runtime:" + path.name, min(chunk, size - offset), 1) for offset in range(0, size, chunk)]
        runtime.extend(opening + identity + reads + [("runtime_EOF:" + path.name, 1, 1)] + final_identity)
        if path in codec:
            runtime.extend(descriptor + access)
        for parent in path.parents:
            if parent not in parents:
                runtime.extend(opening + identity + descriptor + access)
                parents.add(parent)
    assert initial_count == 4 and len(parents) == measured["runtime_ancestors"] == 27
    runtime_meter = stats(runtime)
    assert runtime_meter == {key: measured["runtime_original_meter"][key] for key in runtime_meter}
    assert runtime_meter == {"read_requests": 43208651, "calls": 2425}

    bootstrap_base = opening + identity + descriptor + access
    def bootstrap(label, size):
        return bootstrap_base + [(label, size + 1, 1)] + final_identity + seek

    path_check = method("require_bootstrap_source_path")
    assert "0 < size <= 131072" in ast.unparse(path_check)
    plan_max = 131072
    draft_width = len(inputs["draft"])
    driver_width = draft["driver"]["bytes"]
    events = runtime + bootstrap("plan_original_body_and_EOF", plan_max) + bootstrap("driver_original_body_and_EOF", driver_width)
    maximum = stats(events)
    assert maximum == {"read_requests": 43394958, "calls": 2459}
    formula_constant = maximum["read_requests"] - plan_max
    limits = {name: check_meter(env["charge"], cap, events) for name, cap in
              (("V906_body_floor_only", floor["manager_body_floor_before_directory_create"]),
               ("selected_max_plan_exact", maximum["read_requests"]),
               ("selected_max_plan_one_short", maximum["read_requests"] - 1))}
    assert limits["V906_body_floor_only"]["issue"] == limits["selected_max_plan_one_short"]["issue"] == "CC02_WORK_READ_LIMIT"
    assert limits["selected_max_plan_exact"]["issue"] is None
    assert limits["selected_max_plan_one_short"]["first_refused_operation"] == "source_end_file_standard"

    exact = method("exact")
    assert [ast.unparse(call.args[0]) for call in calls(exact, "source.read")] == ["size + 1"]
    config = method("configure_positive_manager")
    exact_call, = calls(config, "exact")
    assert exact_call.lineno < calls(config, "sdk.new_budget")[0].lineno
    sdk_read = assignment(manager.body, "sdk_raw").value
    assert ast.unparse(sdk_read.func) == "exact"
    sdk_width = ast.literal_eval(sdk_read.args[1])
    assert sdk_width == len(inputs["sdk_defaults"])
    before_meter_max = sdk_width + 1 + plan_max + 1
    combined_max = maximum["read_requests"] + before_meter_max
    result = {
        "schema":"g2-v926-native-manager-prefix-tariff/1",
        "state":"V891_SELECTED_METERED_PREFIX_RECONCILED_WITH_V894",
        "sources":{"V906":floor_ref, **floor["sources"]},
        "runtime_observed_and_reconstructed":runtime_meter,
        "tariff":{"runtime_sources":len(paths), "directory_ancestors":len(parents), "declared_directory_ancestors_pinned_first":initial_count,
                  "guarded_runtime_files":len(codec), "source_metadata_read_request_bytes":1128,
                  "identity_read_request_bytes":1080, "descriptor_and_access_read_request_bytes":5120,
                  "bootstrap_plan_and_driver_metadata_read_request_bytes":12496},
        "plan_length_legal_range":[1, plan_max],
        "plan_length_is_conditional":True,
        "manager_metered_prefix_formula":{"constant":formula_constant,"per_plan_body_byte":1,"maximum_at_legal_width":maximum},
        "manager_metered_at_current_unapproved_draft_width":formula_constant + draft_width,
        "before_manager_meter_bootstrap_formula":{"constant":sdk_width + 2,"per_plan_body_byte":1,"maximum_at_legal_width":before_meter_max,
                                                 "scope":"SDK and initial plan exact reads. These are outside the manager owner meter."},
        "selected_joint_of_these_prefixes_maximum_bytes":combined_max,
        "replay_only":limits,
        "formal_approved_resources":draft["formal_approved_resources"],
        "formal_native_starts":0,"formal_native_remaining":1,"formal_dispatch_allowed":False,
        "scope":"Selected requests through bootstrap-origins checks before control directory creation. Admin and other authority metadata, post-directory control readback, other owners, failure tail, implicit I/O and whole joint caps remain separate.",
    }
    with (HERE / "selected_prefix.unapproved.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2, ensure_ascii=False)
        out.write("\n")
    print(json.dumps({"state":result["state"],"owner_prefix":maximum,"prefix_before_meter_max":before_meter_max,
                      "combined_selected":combined_max,"budgets":limits}))


if __name__ == "__main__":
    main()
