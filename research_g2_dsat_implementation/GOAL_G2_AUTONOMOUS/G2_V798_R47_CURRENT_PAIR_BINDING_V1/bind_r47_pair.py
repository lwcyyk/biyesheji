"""Bind the exact R47 supervisor and archive verifier after their separate ordinary readback."""

import argparse
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PACKAGE_PATH = ROOT / "G2_V797_R47_V792_V793_PAIRED_PUBLICATION_V1/package.frozen.json"
PACKAGE_SHA = "50e9ae3c85fb9957f627e134fe77afd464176e6d60edbe66ee41c7acd48f63a4"
V793 = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V793_PARTIAL_ACCEPTANCE_V1.json', 'bytes': 5346, 'sha256': '50d48b61a74481940f79c44229da46fe64bf73399db1d7849a28177d7e626395'}
V778_PATH = ROOT / "G2_V778_PROTECTED_READBACK_ROUTE_JOIN_V1/join_published_routes.py"
V778_SHA = "169b032cf9f722b91a0a72866eb3578bedea5950ea62d153c51305421450f99b"
ROLES = ("R47Supervisor", "R47ArchiveVerifier")
OUTPUT = HERE / "r47_current_sources.actual.json"


def require(value, issue):
    if not value:
        raise ValueError(issue)


def helpers():
    with V778_PATH.open("rb", buffering=0) as source:
        raw = source.read(16385)
    require(sha256(raw).hexdigest() == V778_SHA, "V798_V778_SOURCE")
    result = {"__file__": str(V778_PATH), "__name__": "_v798_v778_reader"}
    exec(compile(raw, str(V778_PATH), "exec", dont_inherit=True), result)
    return result


def path_present(path):
    try:
        path.stat()
    except FileNotFoundError:
        return False
    return True


def check_publication(p, entries, pub, pub_ref, terminal):
    require(pub["schema"] == "g2-v797-r47-normal-archive-pair-publication/1" and
            pub["state"] == "PASS_PUBLICATION_R47_NORMAL_ARCHIVE_PAIR_ONLY" and
            pub["intents"] == pub["returned_creates"] == len(ROLES) and
            pub["role_starts"] == pub["automatic_retries"] == pub["formal_native_starts"] == 0,
            "V798_PUBLICATION_STATE")
    require(terminal["schema"] == "g2-v797-protected-original-exit/1" and terminal["native_exit"] == 0 and
            terminal["original_terminal"] is True and terminal["original_close_returned"] is True and
            terminal["stdout_eof"] is True and terminal["stderr_eof"] is True and
            terminal["publication_path"] == pub_ref["path"] and terminal["publication_sha256"] == pub_ref["sha256"] and
            terminal["wrapper_source_sha256"] == p["wrapper"]["sha256"] and
            terminal["publisher_source_sha256"] == p["publisher"]["sha256"] and
            terminal["input_sha256"] == p["inputs"]["sha256"] and
            terminal["parent_pid"] == p["console"]["pid"] == pub["original_console"]["pid"] and
            str(terminal["parent_created"]) == str(pub["original_console"]["created"]) == p["console"]["created"] and
            pub["original_console"]["image"] == p["console"]["image"] and
            pub["original_console"]["exited"] == 0 and pub["original_console"]["in_job"] is False and
            terminal["child_pid"] == pub["publisher_identity"]["pid"] and
            str(terminal["child_created"]) == str(pub["publisher_identity"]["created"]) and
            int(terminal["child_exited"]) >= int(terminal["child_created"]) > 0 and terminal["child_job"] is False,
            "V798_ORIGINAL_TERMINAL")
    require([entry["role"] for entry in entries] == list(ROLES) and
            len(pub["objects"]) == len(ROLES) and [row["role"] for row in pub["objects"]] == list(ROLES),
            "V798_PAIR_WIDTH")


def checked_objects(kit, entries, pub, ordinary, pub_ref, terminal):
    require(ordinary["schema"] == "g2-v797-r47-normal-archive-pair-independent-readback/1" and
            ordinary["state"] == "PASS_INDEPENDENT_READBACK_R47_NORMAL_ARCHIVE_PAIR_ONLY" and
            ordinary["publication_sha256"] == pub_ref["sha256"] and
            ordinary["independent_exit"] == terminal and ordinary["formal_native_starts"] == 0 and
            ordinary["meter_snapshot_before_final_record"]["live_handles"] == 0,
            "V798_INDEPENDENT_READBACK_SCOPE")
    index = kit["index_rows"]
    role = kit["role_key"]
    expected = {row["role"]: {**row["frozen_source"], "path": row["protected_target"]} for row in entries}
    matched = kit["verified_rows"](expected, index(ordinary["objects"], role, len(ROLES)),
                                  index(pub["objects"], role, len(ROLES)))
    require(all(not row["directory"] and row["owner"] == "S-1-5-32-544" for row in matched.values()),
            "V798_PAIRED_OBJECT_PROTECTION")
    return {name: {**row, "readback_state": "PASS", "descriptor_protected": True}
            for name, row in matched.items()}


def validate_fixture_scope(kit, p, matched):
    model = json.loads(kit["fixed"](V793))
    test = json.loads(kit["fixed"](p["fixture_basis"]))
    actual = json.loads(kit["fixed"](test["actual_join"]))
    require(test["state"] == "V796_R47_ORDINARY_BINARY_NORMAL_WITNESS_AND_ARCHIVE_ACTUAL_PASS" and
            actual["state"] == "PASS_ORDINARY_NORMAL_ARCHIVE_COMPONENT_ONLY" and
            actual["inner_result_fields_modeled"] is True and
            actual["verified"]["full_formal_acceptance"] is False and
            actual["formal_starts"] == test["formal_native_starts"] == 0 and
            all(value is None for value in test["formal_approved_resources"].values()),
            "V798_FIXTURE_SCOPE")
    expected = {"R47Supervisor": model["candidate_supervisor"],
                "R47ArchiveVerifier": model["combined_archive_verifier"]}
    require(all(matched[role][key] == expected[role][key] for role in ROLES for key in ("bytes", "sha256")) and
            actual["outer"]["supervisor_source_sha256"] == matched["R47Supervisor"]["sha256"],
            "V798_CURRENT_FIXTURE_SOURCE_PAIR")
    previous = json.loads(kit["fixed"](p["prior_v766_ordinary_readback"]))
    old_supervisor, = (row for row in previous["objects"] if row["role"] == "R47Supervisor")
    require(old_supervisor["identity"] not in {row["identity"] for row in matched.values()},
            "V798_PRIOR_PHYSICAL_ID_REUSED")
    return {"selected": matched, "fixture_ordinary_join": test["actual_join"],
            "fixture_basis": p["fixture_basis"], "requires_formal_outer_entry": True,
            "formal_approved_resources": test["formal_approved_resources"], "formal_dispatch_allowed": False}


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
                "V798_ORIGINAL_STREAM:" + lane)
    if not path_present(reader):
        return "TERMINAL_READY_FOR_ORDINARY_READBACK", None
    ordinary, readback_ref = receipt(reader, 65536)
    matched = checked_objects(kit, entries, pub, ordinary, pub_ref, terminal)
    result = {"publication": pub_ref, "protected_exit": terminal_ref, "ordinary_readback": readback_ref,
              "current_r47": validate_fixture_scope(kit, p, matched), "formal_dispatch_allowed": False,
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
            require(kit["doc"](OUTPUT) == result, "V798_EXISTING_BINDING_MISMATCH")
            state = "PHYSICAL_SOURCE_BINDING_PRESENT"
        elif args.record:
            kit["record"](OUTPUT, result)
            state = "PHYSICAL_SOURCE_BINDING_RECORDED"
    print(json.dumps({"state": state, "formal_starts": 0}, ensure_ascii=False))


if __name__ == "__main__":
    main()
