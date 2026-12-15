"""Build the V632 Entry document change against a new, unpublished Native chain."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V610 = BASE / "G2_V610_R8_POST_COMMIT_WINDOW_V1"
V622 = BASE / "G2_V622_NATIVE_OBSERVER_R7_SHARED_RECORDS_V1"
V632 = BASE / "G2_V632_NATIVE_BIRTH_RECEIPT_DOCUMENT_ORDER_V1"
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1")
ORDER = ("S", "ROOT", "Entry", "issuer")


def verified(path, expected_sha):
    body = path.read_bytes()
    if sha256(body).hexdigest() != expected_sha:
        raise ValueError(f"Changed build input: {path}")
    return body


def main():
    helper_path = BASE / "G2_V590_NATIVE_P14_REBIND_BUILD_V1" / "build_chain.py"
    helper_bytes = verified(helper_path, "14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d")
    tools = {"__file__": str(helper_path), "__name__": "_v633_existing_build_functions"}
    exec(compile(helper_bytes, str(helper_path), "exec"), tools)
    read, ref, create = (tools[k] for k in ("pinned", "ref", "create"))
    one, width = (tools[k] for k in ("swap_once", "swap_define_number"))
    build, record = (tools[k] for k in ("build", "record"))

    current_path = V610 / "build_chain.actual.json"
    current_bytes = verified(current_path, "871709904c8a7c3aec1b3bd195bcf0d800523e82c4637c0d7e93cc2803bbe113")
    current = json.loads(current_bytes)
    receipt_path = V632 / "document_order.actual.json"
    receipt_bytes = verified(receipt_path, "bf412f0cd51dd45192b6fc84e9bdf5098823554957492b6be918c411e37162ec")
    receipt = json.loads(receipt_bytes)
    if json.loads(read(receipt["syntax"]))["exit"] != 0:
        raise ValueError("The current Entry source needs a successful syntax record")
    retention_path = V622 / "shared_retention.actual.json"
    retention_bytes = verified(retention_path, "e74720f31e6ee94496eed120795b547086867df5576f04df4e2e7017b6b5dab3")
    retention = json.loads(retention_bytes)

    native = current["builds"]
    old_names = {role: Path(native[role]["binary"]["path"]).name for role in ORDER}
    old_names["Observer"] = Path(current["observer"]["path"]).name
    names = {role: one(leaf, "v610", "v633", role) for role, leaf in old_names.items()}
    tools["NEW_NAMES"] = names
    tools["SOURCE_DIRS"] = {role: Path(native[role]["source"]["path"]).parent for role in ORDER}
    tools["BUILD_FILES"] = dict.fromkeys(ORDER, "build.actual.json")
    for role, source_dir in tools["SOURCE_DIRS"].items():
        if json.loads((source_dir / "build.actual.json").read_bytes()) != native[role]:
            raise ValueError(f"Changed compiler history: {role}")

    code = HERE / "CANDIDATE"
    baseline_root = V610 / "CANDIDATE"
    rows = [row["candidate"] for row in current["isolated_sources"]]
    rows.extend(current["added_sources"].values())
    staged = set()
    sources = []
    builds = {}
    code.mkdir()

    def stage(row):
        relative = Path(row["path"]).relative_to(baseline_root)
        location = relative.as_posix()
        baseline = read(row)
        selected = row
        if location == "Entry/entry_candidate.c":
            selected = receipt["entry_consumer"]
        if row == current["observer"]:
            selected = retention["observer"]
        text = (baseline if selected == row else read(selected)).decode("utf-8")
        for role, old_leaf in old_names.items():
            text = text.replace(old_leaf, names[role])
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
        if relative.name == "g2_native_job_zip_control_v14.py" and body != baseline:
            raise ValueError("P14 bytes changed")
        if any(leaf.encode("ascii") in body for leaf in old_names.values()):
            raise ValueError(f"Stale role leaf in {relative}")
        output = code / names["Observer"] if row == current["observer"] else code / relative
        output.parent.mkdir(exist_ok=True)
        create(output, body)
        sources.append({"baseline": row, "input": selected, "candidate": ref(output, body)})
        staged.add(location)

    for row in rows:
        if Path(row["path"]).parent == baseline_root:
            stage(row)
    for role in ORDER:
        for row in rows:
            if Path(row["path"]).parent == baseline_root / role:
                stage(row)
        source_name = Path(native[role]["source"]["path"]).name
        builds[role] = build(role, code / role / source_name)
    if len(staged) != len(rows):
        raise ValueError("The staged C source set differs from the baseline manifest")

    observer = code / names["Observer"]
    observer_bytes = observer.read_bytes()
    driver = retention["driver"]
    driver_bytes = read(driver)
    compile(observer_bytes, str(observer), "exec")
    compile(driver_bytes, driver["path"], "exec")
    record(HERE / "build_chain.actual.json", {
        "schema": "g2-v633-native-document-order-build/1",
        "state": "COMPILED_NATIVE_DOCUMENT_ORDER_CANDIDATE",
        "V610": ref(current_path, current_bytes),
        "V632": ref(receipt_path, receipt_bytes),
        "V622": ref(retention_path, retention_bytes),
        "scope": ref(HERE / "SCOPE.md", (HERE / "SCOPE.md").read_bytes()),
        "build_order": list(ORDER),
        "isolated_sources": sources,
        "builds": builds,
        "observer": ref(observer, observer_bytes),
        "observer_future_protected_path": str(PROTECTED / observer.name),
        "refusal_only_driver": driver,
        "existing_P14_retained": True,
        "positive_driver_qualified": False,
        "protected_publications": 0,
        "production_role_starts": 0,
        "formal_native_starts": 0,
        "formal_native_remaining": 1,
        "qualified_for_dispatch": False,
    })


if __name__ == "__main__":
    main()
