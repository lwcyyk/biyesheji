"""Verify the V785 publication and bind its two objects to the current route."""

import argparse
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PACKAGE_PATH = ROOT / "G2_V785_NATIVE_V784_PAIRED_PUBLICATION_V1/package.frozen.json"
PACKAGE_SHA = "f52a15ec48ac0a649a2161fa32ca432a255516e1edd6f05edfb4f3bb169a1b5b"
V778_PATH = ROOT / "G2_V778_PROTECTED_READBACK_ROUTE_JOIN_V1/join_published_routes.py"
V778_SHA = "169b032cf9f722b91a0a72866eb3578bedea5950ea62d153c51305421450f99b"
ROLES = ("PositiveDriver", "PositiveManager")
OUTPUT = HERE / "native_current_sources.actual.json"


def require(value, issue):
    if not value:
        raise ValueError(issue)


def helpers():
    with V778_PATH.open("rb", buffering=0) as source:
        raw = source.read(16385)
    require(sha256(raw).hexdigest() == V778_SHA, "V786_V778_SOURCE")
    result = {"__file__": str(V778_PATH), "__name__": "_v786_v778_reader"}
    exec(compile(raw, str(V778_PATH), "exec", dont_inherit=True), result)
    return result


def path_present(path):
    try:
        path.stat()
    except FileNotFoundError:
        return False
    return True


def check_publication(p, entries, pub, pub_ref, terminal):
    require(pub["schema"] == "g2-v785-native-observer-pair-publication/1" and
            pub["state"] == "PASS_PUBLICATION_NATIVE_V784_PAIR_ONLY" and
            pub["intents"] == pub["returned_creates"] == len(ROLES) and
            pub["role_starts"] == pub["automatic_retries"] == pub["formal_native_starts"] == 0,
            "V786_PUBLICATION_STATE")
    require(terminal["schema"] == "g2-v785-protected-original-exit/1" and terminal["native_exit"] == 0 and
            terminal["original_terminal"] is True and terminal["original_close_returned"] is True and
            terminal["stdout_eof"] is True and terminal["stderr_eof"] is True and
            terminal["publication_path"] == pub_ref["path"] and terminal["publication_sha256"] == pub_ref["sha256"] and
            terminal["wrapper_source_sha256"] == p["wrapper"]["sha256"] and
            terminal["publisher_source_sha256"] == p["publisher"]["sha256"] and
            terminal["input_sha256"] == p["inputs"]["sha256"] and
            terminal["parent_pid"] == p["console"]["pid"] == pub["original_console"]["pid"] and
            str(terminal["parent_created"]) == str(pub["original_console"]["created"]) == p["console"]["created"] and
            terminal["child_pid"] == pub["publisher_identity"]["pid"] and
            str(terminal["child_created"]) == str(pub["publisher_identity"]["created"]) and
            int(terminal["child_exited"]) >= int(terminal["child_created"]) > 0 and terminal["child_job"] is False,
            "V786_ORIGINAL_TERMINAL")
    require([entry["role"] for entry in entries] == list(ROLES) and
            len(pub["objects"]) == len(ROLES) and [row["role"] for row in pub["objects"]] == list(ROLES),
            "V786_PAIR_WIDTH")


def checked_objects(kit, entries, pub, ordinary, pub_ref, terminal):
    require(ordinary["schema"] == "g2-v785-native-observer-pair-independent-readback/1" and
            ordinary["state"] == "PASS_INDEPENDENT_READBACK_NATIVE_V784_PAIR_ONLY" and
            ordinary["publication_sha256"] == pub_ref["sha256"] and
            ordinary["independent_exit"] == terminal and ordinary["formal_native_starts"] == 0 and
            ordinary["meter_snapshot_before_final_record"]["live_handles"] == 0,
            "V786_INDEPENDENT_READBACK_SCOPE")
    index = kit["index_rows"]
    role = kit["role_key"]
    expected = {row["role"]: {**row["frozen_source"], "path": row["protected_target"]} for row in entries}
    matched = kit["verified_rows"](expected, index(ordinary["objects"], role, len(ROLES)),
                                  index(pub["objects"], role, len(ROLES)))
    require(all(not row["directory"] and row["owner"] == "S-1-5-32-544" for row in matched.values()),
            "V786_PAIRED_OBJECT_PROTECTION")
    return {name: {**row, "readback_state": "PASS", "descriptor_protected": True}
            for name, row in matched.items()}


def merge_catalogue(kit, v784, matched):
    basis = v784["predecessor_objects"]["catalogue"]
    catalogue = json.loads(kit["fixed"](basis))["catalogue"]
    patch = v784["current_catalogue_replacement"]
    for field, old, new in (
        ("observer_source_records", v784["predecessor_objects"]["previous_observer"], patch["observer_role_row"]),
        ("protected_role_objects", patch["protected_role_row_before"], patch["protected_role_row"]),
        ("runtime_sources", patch["runtime_row_before"], patch["runtime_row_replacement"]),
    ):
        rows = catalogue[field]
        require(rows.count(old) == 1, "V786_CATALOGUE_PREDECESSOR:" + field)
        rows[rows.index(old)] = new
    runtime = catalogue["runtime_sources"]
    require(len(runtime) == len({row["identity"] for row in runtime}) == catalogue["runtime_source_count"] == 167 and
            sum(row["bytes"] for row in runtime) == patch["runtime_body_bytes"], "V786_RUNTIME_SOURCE_SET")
    catalogue["runtime_body_bytes"] = patch["runtime_body_bytes"]
    catalogue["positive_bootstrap_originals"].update(matched)
    require(not catalogue["dispatch_enabled"] and catalogue["protected_catalogue_reference"] is None and
            all(value is None for value in catalogue["formal_approved_resources"].values()),
            "V786_CATALOGUE_ADMISSION_SCOPE")
    return catalogue


def inspect(kit, p):
    home = PACKAGE_PATH.parent
    publication, end = home / "publication.actual.json", Path(p["protected_exit_witness"])
    reader = home / "independent_readback.actual.json"
    marks = (publication, end, reader, home / "publisher.outer.intent.json", home / "publication.journal.jsonl",
             home / "publisher.stdout.raw", home / "publisher.stderr.raw", *(Path(t) for t in p["targets"].values()))
    if not all(path_present(path) for path in (publication, end)):
        state = "SITE_ACTIVITY_WITHOUT_COMPLETE_TERMINAL" if any(map(path_present, marks)) else "AWAITING_SITE_PUBLICATION"
        return state, None
    receipt = kit["receipt"]
    pub, pub_ref = receipt(publication, 16384)
    terminal, terminal_ref = receipt(end, 8192)
    entries = json.loads(kit["fixed"](p["inputs"]))["entries"]
    check_publication(p, entries, pub, pub_ref, terminal)
    for lane, cap in (("stdout", 16384), ("stderr", 8192)):
        raw_path = home / ("publisher." + lane + ".raw")
        raw = kit["data"](raw_path, cap, terminal[lane + "_sha256"])
        require(terminal[lane + "_path"] == str(raw_path) and len(raw) == terminal[lane + "_bytes"],
                "V786_ORIGINAL_STREAM:" + lane)
    if not path_present(reader):
        return "TERMINAL_READY_FOR_ORDINARY_READBACK", None
    ordinary, readback_ref = receipt(reader, 65536)
    matched = checked_objects(kit, entries, pub, ordinary, pub_ref, terminal)
    v784 = json.loads(kit["fixed"](p["v784_basis"]))
    base = json.loads(kit["fixed"](v784["protected_route_basis"]))
    require(not base["formal_dispatch_allowed"] and base["formal_starts"] == 0, "V786_BASE_ROUTE_SCOPE")
    roles = base["roles"]
    roles["source_roles"].update(matched)
    catalogue = merge_catalogue(kit, v784, matched)
    require(roles["observer_source_records"] == catalogue["observer_source_records"], "V786_PHYSICAL_OBSERVER_SET")
    result = {"publication": pub_ref, "protected_exit": terminal_ref, "ordinary_readback": readback_ref,
              "native_route": roles, "catalogue": catalogue, "formal_dispatch_allowed": False,
              "formal_starts": 0}
    return "PHYSICAL_SOURCE_BINDING_READY", result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    kit = helpers()
    path = PACKAGE_PATH
    body = kit["data"](path, 8192, PACKAGE_SHA)
    state, result = inspect(kit, json.loads(body))
    if result is not None:
        result["package"] = kit["ref"](path, body)
        if path_present(OUTPUT):
            require(kit["doc"](OUTPUT) == result, "V786_EXISTING_BINDING_MISMATCH")
            state = "PHYSICAL_SOURCE_BINDING_PRESENT"
        elif args.record:
            kit["record"](OUTPUT, result)
            state = "PHYSICAL_SOURCE_BINDING_RECORDED"
    print(json.dumps({"state": state, "formal_starts": 0}, ensure_ascii=False))


if __name__ == "__main__":
    main()
