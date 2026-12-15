"""Compare current and candidate prefix verification using the V857 original witness."""

import ast
import difflib
import gc
from hashlib import sha256
import json
from pathlib import Path
import tracemalloc


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CURRENT = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\archive_receipt_r839.py")
CANDIDATE = HERE / "archive_receipt_r883.py"


def digest(data):
    return sha256(data).hexdigest()


def ref(path, body):
    return {"path": str(path), "bytes": len(body), "sha256": digest(body)}


def pinned(row):
    path = Path(row["path"])
    raw = path.read_bytes()
    assert ref(path, raw) == row
    return raw


def load(path, body):
    scope = {"__file__": str(path), "__name__": "_r883_bound_archive_library"}
    exec(compile(body, str(path), "exec", dont_inherit=True), scope)
    return scope


def measured(function, raw, marker):
    gc.collect()
    tracemalloc.start()
    try:
        result = function(raw, marker)
        return result, tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def rejected(fn):
    try:
        fn()
    except (ValueError, RuntimeError) as error:
        return type(error).__name__, str(error)
    raise AssertionError("Expected prefix rejection")


def main():
    base_raw, next_raw = CURRENT.read_bytes(), CANDIDATE.read_bytes()
    assert digest(base_raw) == "72b747609516a39a8ab73bf789ce219f8b9780d0bd760046bd2512f27f35f908"
    a, b = ast.parse(base_raw), ast.parse(next_raw)
    assert len(a.body) == len(b.body)
    changes = [(getattr(x, "name", None), getattr(y, "name", None)) for x, y in zip(a.body,b.body,strict=True)
               if ast.dump(x) != ast.dump(y)]
    assert changes == [("verify_prefix", "verify_prefix")]
    current, candidate = load(CURRENT, base_raw), load(CANDIDATE, next_raw)
    v857_path = ROOT / "G2_V857_PARTIAL_ACCEPTANCE_V1.json"
    v857 = json.loads(v857_path.read_bytes())
    evidence = v857["evidence"]
    raw = pinned(evidence["physical_witness"])
    stdout, stderr = pinned(evidence["stdout"]), pinned(evidence["stderr"])
    terminal = json.loads(pinned(evidence["supervisor_terminal"]))
    frame = json.loads(stdout)
    marker = frame["prefix"]
    assert (len(raw), marker["bytes"], len(raw) - marker["bytes"]) == (112885, 112373, 512)
    actual_lines = raw[:marker["bytes"]].splitlines(keepends=True)
    assert len(actual_lines) == marker["sequence"] and all(s.endswith(b"\n") for s in actual_lines)
    longest = max(map(len, actual_lines))
    del actual_lines
    current_peaks, candidate_peaks = [], []
    for _ in range(3):
        state_a, peak_a = measured(current["verify_prefix"], raw, marker)
        state_b, peak_b = measured(candidate["verify_prefix"], raw, marker)
        assert state_a == state_b
        current_peaks.append(peak_a)
        candidate_peaks.append(peak_b)
    assert max(candidate_peaks) < min(current_peaks)

    def archive(part):
        return part["verify_failure"](terminal, stdout, stderr, policy_sha256=frame["policy_sha256"],
              witness_path=Path(evidence["physical_witness"]["path"]), witness_cap=524288, stderr_cap=8192,
              hold_read=lambda path: path.open("rb", buffering=0))
    old_receipt, new_receipt = archive(current), archive(candidate)
    assert old_receipt == new_receipt
    assert new_receipt["disposition"] == "UNKNOWN_NO_RETRY" and new_receipt["retained_unconfirmed_suffix_bytes"] == 512
    assert not new_receipt["formal_completion"]

    empty = {"bytes": 0, "sequence": 0, "sha256": current["EMPTY_HEAD"]}
    assert current["verify_prefix"](b"unconfirmed", empty) is candidate["verify_prefix"](b"unconfirmed", empty) is None
    first = raw[:raw.index(b"\n") + 1]
    tests = {
        "missing_prefix_newline": (first.rstrip(b"\n"), len(first) - 1),
        "bare_carriage_return": (first.replace(b"\n", b"\r"), len(first)),
        "noncanonical_crlf": (first.replace(b"\n", b"\r\n"), len(first) + 1),
        "wrong_prefix_head": (first, len(first)),
        "malformed_json": (b"{\n", 2),
    }
    failures = {}
    for name, (data, size) in tests.items():
        probe = empty | {"bytes": size}
        one = rejected(lambda: current["verify_prefix"](data, probe))
        two = rejected(lambda: candidate["verify_prefix"](data, probe))
        assert one == two, (name, one, two)
        failures[name] = two

    old_raw_buffers = len(raw) + 2 * marker["bytes"]
    new_raw_buffers = len(raw) + longest
    diff = "".join(difflib.unified_diff(base_raw.decode().splitlines(keepends=True), next_raw.decode().splitlines(keepends=True),
                                      fromfile=CURRENT.name, tofile=CANDIDATE.name))
    (HERE / "source.diff").write_text(diff, encoding="utf-8", newline="\n")
    result = {"schema": "g2-v883-r47-prefix-window-check/1", "state": "PASS_V857_ARCHIVE_SAME_RECEIPT_PREFIX_WINDOW",
              "source": ref(CURRENT, base_raw), "candidate": ref(CANDIDATE, next_raw), "actual_V857": evidence["physical_witness"],
              "selected_raw_buffers": {"original_body_bytes": len(raw), "confirmed_prefix_bytes": marker["bytes"],
                    "unconfirmed_suffix_bytes": len(raw)-marker["bytes"], "longest_prefix_line": longest,
                    "previous_coexistent_bytes": old_raw_buffers, "candidate_coexistent_bytes_upper": new_raw_buffers,
                    "selected_raw_buffer_saving_lower": old_raw_buffers-new_raw_buffers},
              "ordinary_cpython_incremental_allocation_peaks": {"old_bytes": current_peaks, "candidate_bytes": candidate_peaks,
                    "scope": "tracemalloc started after loading the existing witness and both code definitions; only allocations during prefix verification."},
              "unchanged_original_disposition": new_receipt["disposition"], "readback_requested_bytes": new_receipt["witness_read_requested"],
              "first_failure_issues_preserved": failures, "protected_writes": 0, "formal_native_starts": 0, "formal_R47_starts": 0}
    with (HERE / "prefix_window.controls.actual.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({key: result[key] for key in ("state", "selected_raw_buffers", "ordinary_cpython_incremental_allocation_peaks")}))


if __name__ == "__main__":
    main()
