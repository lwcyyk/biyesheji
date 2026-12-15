"""Recompute the current Native manager's mandatory named read floor without a launch."""

import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent


def pin(path, checksum):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == checksum, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": checksum}


def selected_code(tree, name):
    return next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)


def first_body_crossing(rows, cap, chunk):
    running = 0
    for index, row in enumerate(rows, 1):
        left = row["bytes"]
        offset = 0
        while left:
            request = min(chunk, left)
            if running + request > cap:
                return {"ordinal": index, "leaf": Path(row["path"]).name, "offset_bytes": offset,
                        "body_and_eof_before_request": running, "requested": request}
            running += request
            left -= request
            offset += request
        if running + 1 > cap:
            return {"ordinal": index, "leaf": Path(row["path"]).name, "offset_bytes": offset,
                    "body_and_eof_before_request": running, "requested": 1}
        running += 1
    raise ValueError("DEFAULT_CAP_COVERS_WHOLE_SOURCE_CATALOGUE")


def main():
    draft, draft_ref = pin(BASE / "G2_V892_NATIVE_PHYSICAL_ROSTER_REBIND_V1/UNAPPROVED_MANAGER_BASE_V891.json",
                           "0a6881f480091b83c10dbc46b0528ddc75f5e8a6f3c8dd1862e7447fd2022b51")
    observed, observed_ref = pin(BASE / "G2_V894_NATIVE_V891_JOINED_SOURCE_WINDOW_V1/joined_native_sources.actual.json",
                                 "ca5cafe6b5f82ee90bdd4b40c144cd38f8342e5a2a4a73f610cfb37c3b1b638b")
    manager, manager_ref = pin(BASE / "G2_V891_NATIVE_V890_SEVEN_OBJECT_PUBLICATION_V1/management_host.positive_candidate_v891.py",
                               "6119504b126e8f8e24542adabc111b1a704148a25af827356bc761a5c19d6bdf")
    sdk, sdk_ref = pin(Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py"),
                       "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d")
    runtime, manager_source = json.loads(draft), manager.decode("utf-8")
    assert runtime["dispatch_enabled"] is False and runtime["manager_limits"] is None
    assert all(value is None for value in runtime["formal_approved_resources"].values())
    sources = runtime["runtime_sources"]
    assert len(sources) == runtime["runtime_source_count"] == len({row["path"].casefold() for row in sources}) == 167
    assert all(type(row["bytes"]) is int and row["bytes"] >= 0 for row in sources)

    tree = ast.parse(manager_source)
    chunk = next(ast.literal_eval(item.value) for item in tree.body if isinstance(item, ast.Assign)
                 and any(isinstance(key, ast.Name) and key.id == "SOURCE_READ_CHUNK" for key in item.targets))
    files = ast.get_source_segment(manager_source, selected_code(tree, "pin_source"))
    entire = ast.get_source_segment(manager_source, selected_code(tree, "pin_runtime_sources"))
    start = ast.get_source_segment(manager_source, selected_code(tree, "run_positive_manager"))
    bootstrap = ast.get_source_segment(manager_source, selected_code(tree, "pinned_bootstrap_original"))
    assert chunk == 65536 and "api.read(handle,count)" in files and "api.read(handle,1)" in files
    assert "for source in plan['runtime_sources']" in entire and "pin_source(" in entire
    assert start.index("= pin_runtime_sources(") < start.index("=pin_bootstrap_inputs(") < start.index("api.create_directory(")
    assert "api.read(original,size+1)" in bootstrap

    sdk_tree = ast.parse(sdk)
    names = ("owner_reservations", "default_limits")
    selected = ast.Module(body=[selected_code(sdk_tree, name) for name in names], type_ignores=[])
    namespace = {}
    exec(compile(selected, sdk_ref["path"], "exec", dont_inherit=True), namespace)
    default = namespace["default_limits"]()["R2"]
    defaults = {"manager_owner_default": default["owners"]["manager"]["work_read_bytes"],
                "joint_sdk_default": default["work_read_bytes"]}

    already_measured = json.loads(observed)["runtime_original_meter"]["read_requests"]
    body_floor = sum(row["bytes"] + 1 for row in sources)
    driver = runtime["driver"]["bytes"] + 1
    assert body_floor == 42832395 and driver == 42738 and already_measured == 43208651
    floor = body_floor + driver
    package = {"schema": "g2-v906-native-current-manager-read-floor/1",
               "state": "DEFAULT_R2_OWNER_AND_JOINT_CAPS_BELOW_MANDATORY_BODY_FLOOR",
               "sources": {"draft": draft_ref, "manager": manager_ref, "sdk_defaults": sdk_ref,
                           "existing_ordinary_source_window": observed_ref},
               "mandatory_runtime_body_and_eof_bytes": body_floor,
               "distinct_driver_read_request_bytes": driver,
               "manager_body_floor_before_directory_create": floor,
               "manager_body_floor_excludes_actual_plan": True,
               "existing_observed_runtime_with_metadata_requests": already_measured,
               "defaults": {key: {"bytes": value, "body_floor_shortfall_bytes": floor - value,
                                  "first_crossing_from_runtime_body_and_eof_only": first_body_crossing(sources, value, chunk)}
                            for key, value in defaults.items()},
               "formal_manager_read_cap": None, "formal_global_read_cap": None,
               "formal_approved_resources": runtime["formal_approved_resources"],
               "formal_native_starts": 0, "formal_native_remaining": 1,
               "scope": "Normal path body lower bound only. Observed runtime contains metadata; it is reported separately, not added. No runtime invocation or resource approval."}
    with (HERE / "manager_read_floor.unapproved.json").open("x", encoding="utf-8", newline="\n") as output:
        json.dump(package, output, indent=2, ensure_ascii=False)
        output.write("\n")
    print(json.dumps({key: package[key] for key in ("state", "manager_body_floor_before_directory_create", "defaults")}))


if __name__ == "__main__":
    main()
