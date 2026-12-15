"""Test V10 helper fragmentation and failure accounting with memory stubs."""
import _sha2
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
raw = (here / "targeted_validator.py").read_bytes()
assert _sha2.sha256(raw).hexdigest() == build["sources"]["targeted_validator.py"]["sha256"]
v9 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9")
memory_raw = (v9 / "r56_direct_memory.py").read_bytes()
assert _sha2.sha256(memory_raw).hexdigest() == "4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30"
memory = types.ModuleType("_r56_bootstrap_memory_stub")
exec(compile(memory_raw, str(v9 / "r56_direct_memory.py"), "exec"), memory.__dict__)
target = types.ModuleType("_r56_v10_bootstrap_fragment_fixture")
target.__file__ = str(here / "targeted_validator.py")
sys.modules[target.__name__] = target
exec(compile(raw, target.__file__, "exec"), target.__dict__)
target.ctypes = memory._DirectMemory(None)

class FakeNative:
    def __init__(self, fragments, mode="normal"):
        self.fragments, self.mode, self.requests = list(fragments), mode, []
    def call(self, name, handle, buffer, requested, returned, overlap):
        assert name == "ReadFile" and handle == 123 and overlap is None
        self.requests.append(requested)
        if self.mode == "raise":
            raise RuntimeError("SYNTHETIC_NATIVE_UNKNOWN")
        if self.mode == "error":
            return 0, 5
        if self.mode == "oversized_count":
            returned[:] = (requested + 1).to_bytes(4, "little")
            return 1, 0
        if not self.fragments:
            return 0, 109
        fragment = self.fragments.pop(0)
        assert len(fragment) <= requested
        buffer.view()[:len(fragment)] = fragment
        returned[:] = len(fragment).to_bytes(4, "little")
        return 1, 0

cases = []
for label, fragments, mode, initial, size, expected_result, expected_requests, expected_error in (
    ("fragmented_complete", [b"a", b"b", b"cd"], "normal", 0, 4, b"abcd", [4, 3, 2], None),
    ("fragment_then_eof", [b"ab"], "normal", 0, 4, b"ab", [4, 2], None),
    ("native_return_error", [], "error", 0, 4, None, [4], "R53_WIN32_ReadFile"),
    ("native_exception_unknown", [], "raise", 0, 4, None, [4], "SYNTHETIC_NATIVE_UNKNOWN"),
    ("invalid_returned_count", [], "oversized_count", 0, 4, None, [4], "BOOTSTRAP_READ_COUNT"),
    ("budget_stops_second_read", [b"ab"], "normal", 33554428, 4, None, [4], "BOOTSTRAP_READ_GUARD"),
):
    native = FakeNative(fragments, mode)
    target.PRE_IO, target.ACTIVE_BUDGET = {"calls": 0, "read_bytes": initial}, None
    try:
        value = target.bootstrap_read_exact(native, 123, size)
    except Exception as error:
        assert expected_error is not None and expected_error in str(error)
        state = "REFUSED_OR_UNKNOWN"
    else:
        assert expected_error is None and value == expected_result
        state = "RETURNED"
    assert native.requests == expected_requests
    assert target.PRE_IO["read_bytes"] == initial + sum(expected_requests)
    assert target.PRE_IO["calls"] == len(expected_requests)
    cases.append({"case": label, "state": state, "requests": native.requests,
                  "read_request_charge": target.PRE_IO["read_bytes"] - initial,
                  "io_calls": target.PRE_IO["calls"]})
record = {"schema": "r56-w-bootstrap-fragment-audit/1", "state": "PASS_SCOPED_CONTROLS",
          "source_sha256": build["sources"]["targeted_validator.py"]["sha256"],
          "cases": cases, "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "actual candidate helper with in-memory native return stubs; no real W bootstrap, external deadline or complete native-cost proof"}
with (here / "fragment_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "cases": len(cases)}))
