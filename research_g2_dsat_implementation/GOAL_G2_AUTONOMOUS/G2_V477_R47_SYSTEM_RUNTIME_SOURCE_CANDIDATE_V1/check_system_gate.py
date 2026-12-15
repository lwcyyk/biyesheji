"""Exercise the R477 source gate against current recorded Windows images."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SOURCE = HERE / "run_dsat_poison28_supervisor_r477.py"
OLD = BASE / "G2_V457_REGRESSION_PROTECTED_PREPARATION_V1/r47_sources/r47_code/run_dsat_poison28_supervisor_r457.py"


def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def require(condition, reason):
    if not condition:
        raise AssertionError(reason)


def refusal(label, function, expected):
    try:
        function()
    except Exception as error:
        text = str(error)
        require(expected in text, label + ":" + text)
        return {"case": label, "observed": text, "status": "PASS_REFUSED"}
    raise AssertionError(label + ":ACCEPTED")


def main():
    source = ref(SOURCE)
    old = ref(OLD)
    require(source["sha256"] == sys.argv[1] and
            old["sha256"] == "9b4f6f40fc7507fb2a299396b0d6856a9c35d7e45f2274b78fca3784dfbb15c1",
            "LOCKED_SOURCE_CHANGED")
    slot = {"schema": "r47-system-runtime-admission-component/1", "candidate": source, "baseline": old,
            "actual_formal_starts": 0, "protected_writes": 0, "runs": 1, "automatic_retries": 0}
    with (HERE / "fixture.slot.json").open("x", encoding="utf-8") as stream:
        json.dump(slot, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    report = {**slot, "state": "UNKNOWN_NO_RETRY", "cases": [], "systems": [], "issue": None}
    try:
        candidate = runpy.run_path(str(SOURCE), run_name="_r477_candidate_only")
        previous = runpy.run_path(str(OLD), run_name="_r457_baseline_only")
        catalog = candidate["SYSTEM_RUNTIME_IMAGES"]
        require(len(catalog) == 22, "SYSTEM_CATALOGUE_COUNT")
        ntdll = next(path for path in catalog if path.name.casefold() == "ntdll.dll")
        identity, size, digest = catalog[ntdll]
        report["cases"].append(refusal("baseline_two_links", lambda: previous["checked_path"](ntdll),
                                       "SOURCE_FILE_IDENTITY"))
        report["cases"].append(refusal("system_control_path", lambda: candidate["checked_path"](ntdll),
                                       "SOURCE_FILE_IDENTITY"))
        validator = candidate["PolicyValidator"]()
        for path, (file_id, length, expected) in catalog.items():
            validator.verify_source_file(path, expected, length)
            row = validator.source_reads[-1]
            require(row["state"] == "VERIFIED" and row["file_identity"] == file_id and
                    row["hash_complete"] and row["eof"] and row["close_status"] == "RETURNED_SUCCESS" and
                    row["system_metadata_buffer_requests"] == 96, "VALID_SYSTEM_RUNTIME_ROW")
            report["systems"].append({"path": str(path), "identity": row["file_identity"], "bytes": length,
                                      "sha256": row["sha256"], "eof": row["eof"],
                                      "metadata_buffer_requests": row["system_metadata_buffer_requests"]})
        report["meter"] = validator.io.snapshot(pre_qpc=True)

        def attempt(expected, length):
            return candidate["PolicyValidator"]().verify_source_file(ntdll, expected, length)

        report["cases"].append(refusal("wrong_hash", lambda: attempt("0" * 64, size),
                                       "SYSTEM_RUNTIME_REFERENCE"))
        report["cases"].append(refusal("wrong_length", lambda: attempt(digest, size + 1),
                                       "SYSTEM_RUNTIME_REFERENCE"))
        catalog[ntdll] = ("0" * 48, size, digest)
        try:
            report["cases"].append(refusal("wrong_opened_file_id", lambda: attempt(digest, size),
                                           "SYSTEM_RUNTIME_FILE_ID"))
        finally:
            catalog[ntdll] = (identity, size, digest)

        # Verify the opening and closing checks invoke the same source handle.
        first = candidate["system_file_identity"]
        calls = []
        def altered_end(stream):
            result = first(stream)
            calls.append(stream.fileno())
            if len(calls) == 2:
                result["identity"] = "0" * 48
            return result
        globals_of_method = candidate["PolicyValidator"].read_hashed.__globals__
        globals_of_method["system_file_identity"] = altered_end
        try:
            report["cases"].append(refusal("changed_identity_at_end", lambda: attempt(digest, size),
                                           "SYSTEM_RUNTIME_HANDLE_CHANGED"))
            require(len(calls) == 2 and calls[0] == calls[1], "SAME_FILE_HANDLE")
        finally:
            globals_of_method["system_file_identity"] = first

        with tempfile.TemporaryDirectory(prefix="r477-", dir=HERE) as folder:
            first_path = Path(folder) / "project.py"
            alias = Path(folder) / "project-alias.py"
            first_path.write_bytes(b"r477-control\n")
            report["cases"].append({"case": "ordinary_single_link",
                "old": str(previous["checked_path"](first_path)),
                "candidate": str(candidate["checked_path"](first_path)), "status": "PASS"})
            os.link(first_path, alias)
            report["cases"].append(refusal("project_multiple_links",
                lambda: candidate["checked_path"](first_path), "SOURCE_FILE_IDENTITY"))
            report["cases"].append(refusal("unlisted_multiple_links",
                lambda: candidate["checked_path"](first_path, system_runtime=True), "SYSTEM_RUNTIME_CATALOGUE"))
        report["state"] = "PASS_22_SYSTEM_IMAGES_AND_SCOPED_CONTROLS"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "text": str(error)[:512]}
    with (HERE / "fixture.actual.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    print(report["state"])
    return 0 if report["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
