"""Read the two frozen site handoffs without consuming either quota."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import stat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FROZEN = {
    "V973": {
        "directory": "G2_V973_NATIVE_V971_SEVEN_OBJECT_PUBLICATION_V1",
        "package_sha256": "5715007f8023e326cc32c3650362f66615a202c9ca75089f951a4ea7807c7968",
        "publication_pass": "PASS_PUBLICATION_NATIVE_COHERENT_SEVEN_V973",
        "readback_pass": "PASS_INDEPENDENT_READBACK_NATIVE_COHERENT_SEVEN_V973",
        "count": 7,
    },
    "V998": {
        "directory": "G2_V998_R47_R997_ONE_SOURCE_PROTECTED_PUBLICATION_V1",
        "package_sha256": "050643df96c16f93e17d1b81646b3c36e585117a44dd1f6365f50be9de21a9da",
        "publication_pass": "PASS_PUBLICATION_R47_R997_SUPERVISOR_ONLY",
        "readback_pass": "PASS_INDEPENDENT_READBACK_R47_R997_SUPERVISOR_ONLY",
        "count": 1,
    },
}
OUT = HERE / "frozen_site_publication_status.actual.json"


def bounded(path, cap):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(cap + 1)
    if len(raw) > cap:
        raise ValueError("RECEIPT_WIDTH")
    return raw


def present(path):
    try:
        mode = path.stat().st_mode
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(mode):
        raise ValueError("UNEXPECTED_RECEIPT_OBJECT")
    return True


def classify(spec, package, observed):
    if not observed:
        return "NO_OBSERVED_ATTEMPT"
    publication = observed.get("publication_record")
    protected_exit = observed.get("protected_exit_record")
    readback = observed.get("readback_record")
    if publication is not None and publication.get("state") != spec["publication_pass"]:
        return "PRESERVE_PUBLICATION_OUTCOME"
    if protected_exit is not None and (
        type(protected_exit.get("native_exit")) is not int or protected_exit["native_exit"] != 0
    ):
        return "PRESERVE_PROTECTED_TERMINAL"
    if readback is not None and readback.get("state") != spec["readback_pass"]:
        return "PRESERVE_INDEPENDENT_READBACK_OUTCOME"
    if publication is None or protected_exit is None or "stdout_ref" not in observed or "stderr_ref" not in observed:
        return "PRESERVE_INCOMPLETE_ATTEMPT"

    publisher = publication["publisher_identity"]
    host = package["host"]
    count = spec["count"]
    if not (
        publication["intents"] == publication["returned_creates"] == len(publication["objects"]) == count
        and publication["formal_native_starts"] == 0
        and protected_exit["publication_sha256"] == observed["publication_ref"]["sha256"]
        and protected_exit["publication_path"] == observed["publication_ref"]["path"]
        and protected_exit["parent_pid"] == host["pid"]
        and str(protected_exit["parent_created"]) == str(host["created"])
        and protected_exit["child_pid"] == publisher["pid"]
        and str(protected_exit["child_created"]) == str(publisher["created"])
        and protected_exit["input_sha256"] == package["inputs"]["sha256"]
        and protected_exit["publisher_source_sha256"] == package["publisher"]["sha256"]
        and protected_exit["wrapper_source_sha256"] == package["wrapper"]["sha256"]
        and protected_exit["original_terminal"] is True
        and protected_exit["original_close_returned"] is True
        and protected_exit["child_job"] is False
    ):
        return "PRESERVE_RECEIPT_JOIN_MISMATCH"
    for lane in ("stdout", "stderr"):
        actual = observed[lane + "_ref"]
        if not (
            protected_exit[lane + "_eof"] is True
            and protected_exit[lane + "_path"] == actual["path"]
            and protected_exit[lane + "_bytes"] == actual["bytes"]
            and protected_exit[lane + "_sha256"] == actual["sha256"]
        ):
            return "PRESERVE_RAW_STREAM_JOIN_MISMATCH"
    if readback is None:
        return "TERMINAL_RECORDS_READY_FOR_EXISTING_READBACK"
    if not (
        readback["publication_sha256"] == observed["publication_ref"]["sha256"]
        and readback["independent_exit"] == protected_exit
        and readback["formal_native_starts"] == 0
        and len(readback["objects"]) == count
    ):
        return "PRESERVE_INDEPENDENT_READBACK_JOIN_MISMATCH"
    return "INDEPENDENT_READBACK_RECORD_PRESENT"


def sample_cases(spec, package):
    obj = {
        "publication_record": {"state": spec["publication_pass"], "intents": spec["count"],
                               "returned_creates": spec["count"], "objects": [{}] * spec["count"],
                               "formal_native_starts": 0, "publisher_identity": {"pid": 1, "created": 2}},
        "publication_ref": {"sha256": "a" * 64, "path": "publication.actual.json"},
        "stdout_ref": {"sha256": "b" * 64, "path": "stdout.raw", "bytes": 2},
        "stderr_ref": {"sha256": "c" * 64, "path": "stderr.raw", "bytes": 0},
    }
    host = package["host"]
    exit_record = {
        "native_exit": 0, "publication_sha256": obj["publication_ref"]["sha256"],
        "publication_path": obj["publication_ref"]["path"],
        "parent_pid": host["pid"], "parent_created": host["created"], "child_pid": 1, "child_created": 2,
        "input_sha256": package["inputs"]["sha256"], "publisher_source_sha256": package["publisher"]["sha256"],
        "wrapper_source_sha256": package["wrapper"]["sha256"],
        "original_terminal": True, "original_close_returned": True, "child_job": False,
    }
    for lane in ("stdout", "stderr"):
        for field in ("path", "bytes", "sha256"):
            exit_record[lane + "_" + field] = obj[lane + "_ref"][field]
        exit_record[lane + "_eof"] = True
    obj["protected_exit_record"] = exit_record
    unfinished = {"intent_ref": {"path": "publisher.outer.intent.json"}}
    failed = deepcopy(obj)
    failed["protected_exit_record"]["native_exit"] = 2
    changed = deepcopy(obj)
    changed["stdout_ref"]["bytes"] = 1
    completed = deepcopy(obj)
    completed["readback_record"] = {
        "state": spec["readback_pass"], "publication_sha256": obj["publication_ref"]["sha256"],
        "independent_exit": exit_record, "formal_native_starts": 0, "objects": [{}] * spec["count"],
    }
    cases = {"no_evidence": {}, "only_intent": unfinished, "zero_exit_exact_join": obj,
             "nonzero_exit": failed, "changed_stdout": changed, "readback_record": completed}
    observed = {key: classify(spec, package, value) for key, value in cases.items()}
    assert list(observed.values()) == [
        "NO_OBSERVED_ATTEMPT", "PRESERVE_INCOMPLETE_ATTEMPT", "TERMINAL_RECORDS_READY_FOR_EXISTING_READBACK",
        "PRESERVE_PROTECTED_TERMINAL", "PRESERVE_RAW_STREAM_JOIN_MISMATCH", "INDEPENDENT_READBACK_RECORD_PRESENT",
    ]
    return observed


def inspect(spec):
    location = ROOT / spec["directory"]
    package_path = location / "package.frozen.json"
    package_raw = bounded(package_path, 8192)
    package_digest = sha256(package_raw).hexdigest()
    assert package_digest == spec["package_sha256"]
    package = json.loads(package_raw)
    target_paths = package.get("protected_targets") or [package["protected_target"]]
    assert len(target_paths) == spec["count"]
    paths = {
        "intent": location / "publisher.outer.intent.json", "journal": location / "publication.journal.jsonl",
        "publication": location / "publication.actual.json", "readback": location / "independent_readback.actual.json",
        "protected_exit": Path(package["protected_exit"]),
        "stdout": location / "publisher.stdout.raw", "stderr": location / "publisher.stderr.raw",
    }
    paths.update({f"target_{i}": Path(value) for i, value in enumerate(target_paths)})
    observed = {}
    present_names = []
    try:
        for key, path in paths.items():
            if not present(path):
                continue
            present_names.append(key)
            if key == "journal" or key.startswith("target_"):
                observed[key + "_ref"] = {"path": str(path)}
                continue
            limit = {"protected_exit": 8192, "stdout": 16384, "stderr": 8192}.get(key, 48 << 10)
            raw = bounded(path, limit)
            observed[key + "_ref"] = {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
            if key in {"publication", "readback", "protected_exit"}:
                observed[key + "_record"] = json.loads(raw)
        verdict = classify(spec, package, observed)
        issue = None
    except (OSError, ValueError, KeyError, AttributeError, TypeError) as error:
        verdict = "PRESERVE_UNREADABLE_OR_UNRESOLVED_ARTIFACT"
        issue = type(error).__name__
    return {
        "state": verdict, "observed_receipt_or_target_slots": present_names, "issue": issue,
        "package": {"path": str(package_path), "bytes": len(package_raw), "sha256": package_digest},
        "synthetic_boundary_controls": sample_cases(spec, package),
        "publication_quota_from_frozen_record_if_no_observed_attempt":
            package["publication_attempts_remaining"] if verdict == "NO_OBSERVED_ATTEMPT" else None,
        "independent_readback_quota_from_frozen_record_if_no_observed_attempt":
            package["independent_readback_remaining"] if verdict == "NO_OBSERVED_ATTEMPT" else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", action="store_true")
    options = parser.parse_args()
    report = {"schema": "g2-v1077-frozen-publication-receipt-status/1",
              "scope": "Read-only receipt classification. No process liveness, protection, new publication, new quota or formal dispatch is inferred from these records.",
              "packages": {name: inspect(spec) for name, spec in FROZEN.items()},
              "publication_commands_invoked": 0, "independent_readback_commands_invoked": 0,
              "formal_native_starts": 0, "formal_native_remaining": 1, "formal_dispatch_allowed": False}
    if options.snapshot:
        with OUT.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    print(json.dumps({key: row["state"] for key, row in report["packages"].items()}))
