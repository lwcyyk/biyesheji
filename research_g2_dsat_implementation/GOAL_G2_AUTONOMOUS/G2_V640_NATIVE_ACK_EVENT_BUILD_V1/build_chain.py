"""Rebind and compile the Native role set with the explicit ACK component."""

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V633 = BASE / "G2_V633_NATIVE_DOCUMENT_ORDER_BUILD_V1"
V638 = BASE / "G2_V638_NATIVE_ORIGINAL_ACK_EVENT_COMPONENT_V1"
V639 = BASE / "G2_V639_NATIVE_ACK_EVENT_ORIGINAL_PIPE_V1"
ORDER = ("S", "ROOT", "Entry", "issuer")
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1")


def main():
    from hashlib import sha256

    helper = BASE / "G2_V590_NATIVE_P14_REBIND_BUILD_V1" / "build_chain.py"
    helper_raw = helper.read_bytes()
    if sha256(helper_raw).hexdigest() != "14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d":
        raise ValueError("Build helper changed")
    tools = {"__file__": str(helper), "__name__": "_v640_reuse_build_functions"}
    exec(compile(helper_raw, str(helper), "exec"), tools)
    need, pinned, ref, create = (tools[name] for name in ("need", "pinned", "ref", "create"))
    one, width, build, record = (tools[name] for name in ("swap_once", "swap_define_number", "build", "record"))

    def frozen(path, digest):
        body = path.read_bytes()
        need(sha256(body).hexdigest() == digest, "Changed evidence: " + path.name)
        return json.loads(body), ref(path, body)

    baseline, baseline_ref = frozen(V633 / "build_chain.actual.json",
                                    "f775f56675363b8efc1338f2f6834996c19e703a3de635ed9749670ff3b8fb45")
    component, component_ref = frozen(V638 / "ack_component.actual.json",
                                      "c028e9bfbfb6b5760e6e92cdc3e0e0a571fd5e81bbbca7a929f1cea597f38e99")
    fixture, fixture_ref = frozen(V639 / "original_pipe.actual.json",
                                  "0cbecac36814e1620c2a5699fa06a608de8f3dc398ea9fc589b6095a7791e55c")
    need(fixture["V638_component"] == component_ref and not baseline["qualified_for_dispatch"]
         and fixture["formal_role_starts"] == 0, "UNEXPECTED_BASELINE_SCOPE")
    need(component["issuer_current_headers_syntax"]["exit"] == 0, "ACK_COMPONENT_SYNTAX")

    old_root = V633 / "CANDIDATE"
    native = baseline["builds"]
    old_names = {role: Path(native[role]["binary"]["path"]).name for role in ORDER}
    old_names["Observer"] = Path(baseline["observer"]["path"]).name
    leaves = {role: one(leaf, "v633", "v640", role) for role, leaf in old_names.items()}
    tools["NEW_NAMES"] = leaves
    tools["SOURCE_DIRS"] = {role: Path(native[role]["source"]["path"]).parent for role in ORDER}
    tools["BUILD_FILES"] = dict.fromkeys(ORDER, "build.actual.json")
    for role, directory in tools["SOURCE_DIRS"].items():
        need(json.loads((directory / "build.actual.json").read_bytes()) == native[role],
             "Changed role build recipe: " + role)

    code = HERE / "CANDIDATE"
    code.mkdir()
    rows = [row["candidate"] for row in baseline["isolated_sources"]]
    builds, staged = {}, []

    def stage(source):
        relative = Path(source["path"]).relative_to(old_root)
        location = relative.as_posix()
        original = pinned(source)
        selected = component["issuer"] if location == "issuer/live_issuer.c" else source
        text = (original if selected == source else pinned(selected)).decode("utf-8")
        for role, leaf in old_names.items():
            text = text.replace(leaf, leaves[role])
        if location in ("ROOT/g2_s36_reference_v1.h", "Entry/entry_candidate.c"):
            subject, macro = ("S", "G2_FIXED_S_BYTES") if relative.parts[0] == "ROOT" else ("ROOT", "G2_ROOT_BYTES")
            before, after = native[subject]["binary"], builds[subject]["binary"]
            text = one(text, before["sha256"], after["sha256"], location)
            text = width(text, macro, before["bytes"], after["bytes"])
        if location == "issuer/issuer_role_images_v1.inc":
            for subject in ("Entry", "ROOT", "S"):
                before, after = native[subject]["binary"], builds[subject]["binary"]
                text = one(text, f'{before["bytes"]}ULL, "{before["sha256"]}"',
                           f'{after["bytes"]}ULL, "{after["sha256"]}"', subject)
        body = text.encode("utf-8")
        if relative.name == "g2_native_job_zip_control_v14.py":
            need(body == original, "P14_CHANGED")
        need(not any(leaf.encode("ascii") in body for leaf in old_names.values()), "STALE_ROLE_LEAF:" + location)
        output = code / leaves["Observer"] if source == baseline["observer"] else code / relative
        output.parent.mkdir(exist_ok=True)
        create(output, body)
        staged.append({"baseline": source, "input": selected, "candidate": ref(output, body)})

    for row in rows:
        if Path(row["path"]).parent == old_root:
            stage(row)
    for role in ORDER:
        for row in rows:
            if Path(row["path"]).parent == old_root / role:
                stage(row)
        if role == "issuer":
            header = component["format_header"]
            header_raw = pinned(header)
            header_path = code / role / Path(header["path"]).name
            create(header_path, header_raw)
            staged.append({"input": header, "candidate": ref(header_path, header_raw)})
        entrypoint = Path(native[role]["source"]["path"]).name
        builds[role] = build(role, code / role / entrypoint)
    need(len(staged) == len(rows)+1, "UNEXPECTED_STAGED_SET")

    observer_path = code / leaves["Observer"]
    observer = observer_path.read_bytes()
    driver = component["driver"]
    compile(observer, str(observer_path), "exec")
    compile(pinned(driver), driver["path"], "exec")
    record(HERE / "build_chain.actual.json", {
        "schema": "g2-v640-native-ack-event-build/1",
        "state": "COMPILED_NATIVE_ACK_EVENT_CANDIDATE",
        "V633": baseline_ref, "V638": component_ref, "V639": fixture_ref,
        "scope": ref(HERE / "SCOPE.md", (HERE / "SCOPE.md").read_bytes()),
        "build_order": list(ORDER), "builds": builds, "isolated_sources": staged,
        "observer": ref(observer_path, observer),
        "observer_future_protected_path": str(PROTECTED / observer_path.name),
        "refusal_only_driver": driver, "existing_P14_retained": True,
        "positive_driver_qualified": False, "qualified_for_dispatch": False,
        "protected_publications": 0, "production_role_starts": 0,
        "formal_native_starts": 0, "formal_native_remaining": 1,
    })


if __name__ == "__main__":
    main()
