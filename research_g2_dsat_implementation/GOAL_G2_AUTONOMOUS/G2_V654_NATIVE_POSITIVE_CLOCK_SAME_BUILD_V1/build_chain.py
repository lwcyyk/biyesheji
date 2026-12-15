"""Build the separate Commit clock into a coherent unpublished Native candidate."""

import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V640 = BASE / "G2_V640_NATIVE_ACK_EVENT_BUILD_V1"
V653 = BASE / "G2_V653_NATIVE_BOUNDED_COMMIT_WINDOW_V1"
ROLE_ORDER = ("S", "ROOT", "Entry", "issuer")
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1")


def exact(path, expected):
    body = path.read_bytes()
    if sha256(body).hexdigest() != expected:
        raise ValueError(f"Changed frozen source: {path}")
    return body


def replace_function(text, name, replacement):
    definitions = [node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name == name]
    if len(definitions) != 1:
        raise ValueError(f"Expected one definition of {name}")
    original = ast.get_source_segment(text, definitions[0])
    if text.count(original) != 1:
        raise ValueError(f"Ambiguous replacement for {name}")
    return text.replace(original, replacement, 1)


def function_source(text, name):
    return ast.get_source_segment(text, next(node for node in ast.parse(text).body
        if isinstance(node, ast.FunctionDef) and node.name == name))


def main():
    helper = BASE / "G2_V590_NATIVE_P14_REBIND_BUILD_V1" / "build_chain.py"
    env = {"__file__": str(helper), "__name__": "_v654_existing_native_build"}
    exec(compile(exact(helper, "14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d"),
                 str(helper), "exec"), env)
    need, pinned, ref, create = (env[name] for name in ("need", "pinned", "ref", "create"))
    one, width, build, record = (env[name] for name in ("swap_once", "swap_define_number", "build", "record"))
    current_path = V640 / "build_chain.actual.json"
    current_raw = exact(current_path, "4efa2872b71391090a83bfa7e65737515f661112d8bc1bcf6777c03edac1d0dc")
    current = json.loads(current_raw)
    clock_path = V653 / "commit_window_controls.actual.json"
    clock_raw = exact(clock_path, "3d418f15b818bcb41a1a557a5df81363fef04d55f0f01cc5fc59ec4fdcb0f483")
    clock = json.loads(clock_raw)
    need(clock["issuer_syntax"]["exit"] == clock["poll_fixture_original"]["exit"] == 0
         and not current["qualified_for_dispatch"], "CLOCK_COMPONENT_ADMISSION")
    driver_path = BASE / "G2_V649_NATIVE_POSITIVE_OBSERVER_DRIVER_V1" / "observer_driver.positive_v649.py"
    driver_raw = exact(driver_path, "e4562de35eb96224cbb30d9d9fdd49ab63c878eb34add6dee2e05f914f51236d")
    manager_path = BASE / "G2_V651_NATIVE_POSITIVE_MANAGEMENT_ENTRY_V1" / "management_host.positive_candidate_v651.py"
    manager_raw = exact(manager_path, "594d8123a11759bb1233a62ffdd3d026702f8301ca670350f4c5617e80b4483b")

    old_root = V640 / "CANDIDATE"
    native = current["builds"]
    old_names = {role: Path(native[role]["binary"]["path"]).name for role in ROLE_ORDER}
    old_names["Observer"] = Path(current["observer"]["path"]).name
    leaves = {role: one(leaf, "v640", "v654", role) for role, leaf in old_names.items()}
    env["NEW_NAMES"] = leaves
    env["SOURCE_DIRS"] = {role: Path(native[role]["source"]["path"]).parent for role in ROLE_ORDER}
    env["BUILD_FILES"] = dict.fromkeys(ROLE_ORDER, "build.actual.json")
    for role, directory in env["SOURCE_DIRS"].items():
        need(json.loads((directory / "build.actual.json").read_bytes()) == native[role],
             f"Changed role build recipe: {role}")
    overrides = {
        "issuer/live_issuer.c": clock["sources"]["live_issuer.c"],
        "issuer_clock_admission.inc": clock["sources"]["issuer_clock_admission.inc"],
        "issuer_post_commit_admission.inc": clock["sources"]["issuer_post_commit_admission.inc"],
        old_names["Observer"]: clock["sources"]["g2_native_live_observer_v653.py"],
    }

    code = HERE / "CANDIDATE"
    code.mkdir()
    rows = [row["candidate"] for row in current["isolated_sources"]]
    staged, builds = [], {}

    def stage(row):
        relative = Path(row["path"]).relative_to(old_root)
        location = relative.as_posix()
        baseline = pinned(row)
        selected = overrides.get(location, row)
        text = (baseline if selected == row else pinned(selected)).decode("utf-8")
        for role, leaf in old_names.items():
            text = text.replace(leaf, leaves[role])
        if location in ("ROOT/g2_s36_reference_v1.h", "Entry/entry_candidate.c"):
            role, macro = ("S", "G2_FIXED_S_BYTES") if relative.parts[0] == "ROOT" else ("ROOT", "G2_ROOT_BYTES")
            before, after = native[role]["binary"], builds[role]["binary"]
            text = one(text, before["sha256"], after["sha256"], location)
            text = width(text, macro, before["bytes"], after["bytes"])
        if location == "issuer/issuer_role_images_v1.inc":
            for role in ("Entry", "ROOT", "S"):
                before, after = native[role]["binary"], builds[role]["binary"]
                text = one(text, f'{before["bytes"]}ULL, "{before["sha256"]}"',
                           f'{after["bytes"]}ULL, "{after["sha256"]}"', role)
        body = text.encode("utf-8")
        if relative.name == "g2_native_job_zip_control_v14.py":
            need(body == baseline, "P14_CHANGED")
        need(not any(name.encode("ascii") in body for name in old_names.values()), "STALE_ROLE_LEAF:" + location)
        output = code / leaves["Observer"] if row == current["observer"] else code / relative
        output.parent.mkdir(exist_ok=True)
        create(output, body)
        staged.append({"baseline": row, "input": selected, "candidate": ref(output, body)})

    for row in rows:
        if Path(row["path"]).parent == old_root:
            stage(row)
    for role in ROLE_ORDER:
        for row in rows:
            if Path(row["path"]).parent == old_root / role:
                stage(row)
        source_name = Path(native[role]["source"]["path"]).name
        builds[role] = build(role, code / role / source_name)
    need(len(staged) == len(rows), "UNEXPECTED_STAGED_SET")

    observer_path = code / leaves["Observer"]
    observer_body = observer_path.read_bytes()
    observer_ref = ref(observer_path, observer_body)
    if "'OBSERVER_COMMIT_ACK_WINDOW_EXPIRED'" not in observer_body.decode("utf-8"):
        raise ValueError("Missing observer Commit deadline")
    continuation = pinned(clock["sources"]["positive_continuation.py"]).decode("utf-8")
    positive_driver = replace_function(driver_raw.decode("utf-8"), "continue_positive",
                                       function_source(continuation, "continue_positive"))
    positive_driver = one(positive_driver, "8a4b29ddf215f3a779a77e83378ea307f012ac187ea101365e3b483cbd14e675",
                          observer_ref["sha256"], "observer source check")
    target_driver = HERE / "observer_driver.positive_v654.py"
    driver_body = positive_driver.encode("utf-8")
    driver_ref = ref(target_driver, driver_body)
    manager_clock = pinned(clock["sources"]["manager_clock_window.py"]).decode("utf-8")
    manager = replace_function(manager_raw.decode("utf-8"), "manager_clock_window",
                               function_source(manager_clock, "manager_clock_window"))
    manager = one(manager, "native-formal-positive-v651", "native-formal-positive-v654", "management scope")
    manager = one(manager, "e4562de35eb96224cbb30d9d9fdd49ab63c878eb14ae6dee2e05f914f51236d",
                  driver_ref["sha256"], "replace the mismatched V651 driver pin")
    manager = one(manager, "8a4b29ddf215f3a779a77e83378ea307f012ac187ea101365e3b483cbd14e675",
                  observer_ref["sha256"], "management observer source check")
    for role in ("issuer", "Entry"):
        manager = one(manager, old_names[role], leaves[role], f"management {role} original image")
    target_manager = HERE / "management_host.positive_candidate_v654.py"
    manager_body = manager.encode("utf-8")
    for path, body in ((observer_path, observer_body), (target_driver, driver_body), (target_manager, manager_body)):
        compile(body, str(path), "exec")
    create(target_driver, driver_body)
    create(target_manager, manager_body)
    record(HERE / "build_chain.actual.json", {
        "schema": "g2-v654-native-positive-clock-build/1",
        "state": "COMPILED_NATIVE_POSITIVE_CLOCK_CANDIDATE",
        "V640": ref(current_path, current_raw), "V653": ref(clock_path, clock_raw),
        "scope": ref(HERE / "SCOPE.md", (HERE / "SCOPE.md").read_bytes()),
        "build_order": list(ROLE_ORDER), "builds": builds, "isolated_sources": staged,
        "observer": observer_ref, "observer_future_protected_path": str(PROTECTED / observer_path.name),
        "positive_driver": driver_ref, "positive_manager": ref(target_manager, manager_body),
        "existing_P14_retained": True, "actual_positive_plan_bound": False, "qualified_for_dispatch": False,
        "protected_publications": 0, "production_role_starts": 0,
        "formal_native_starts": 0, "formal_native_remaining": 1,
    })


if __name__ == "__main__":
    main()
