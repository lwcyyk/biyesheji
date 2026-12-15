import base64
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace

root = Path(__file__).resolve().parents[1]
prev = root / "G2_V895_NATIVE_PRECOMMIT_REAL_FILE_CHAIN_FIXTURE_V1"
here = root / "G2_V898_NATIVE_FIXTURE_NESTED_CUSTODY_V1"
fixture_dir = prev / "G2_NATIVE_FORMAL_ATTEMPT_999999"

def read(path, expected=None):
    raw = path.read_bytes()
    result = {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
    if expected is not None:
        assert result["sha256"] == expected
    return result, raw

def save_or_verify(path, raw):
    if path.exists():
        assert path.read_bytes() == raw, path
        return
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)

def module(name, pin):
    reference, raw = read(Path(pin["path"]), pin["sha256"])
    assert pin.get("bytes", reference["bytes"]) == reference["bytes"]
    selected = ModuleType(name)
    selected.__file__ = reference["path"]
    sys.modules[name] = selected
    exec(compile(raw, selected.__file__, "exec", dont_inherit=True), selected.__dict__)
    return selected, reference

package_ref, pkg = read(prev / "package.frozen.json", "ba5edf138e3039c944784075ffd1c0c5b2f3eb6d5b5771d418d43e2464125340")
package = json.loads(pkg)
for name in ("predecessor", "role_source", "wrapper", "inputs"):
    expected = package[name]
    assert read(Path(expected["path"]), expected["sha256"])[0] == expected
intent_ref, intent_raw = read(prev / "handoff.intent.json", "b797c1341a9b1db3e89041e5d02672dcf499b59d128eba506ba9de4d7cf821a8")
actual_ref, actual_raw = read(prev / "handoff.actual.json", "db9843b58e053d233e717f4741575730acd04b606b3378ff89907c80b43e168c")
intent, actual = json.loads(intent_raw), json.loads(actual_raw)
cfg = json.loads(Path(package["inputs"]["path"]).read_bytes())
assert intent["role_source_sha256"] == package["role_source"]["sha256"]
assert intent["wrapper_sha"] == package["wrapper"]["sha256"]
assert actual["console"] == intent["console"] == {
    "pid": package["console"]["pid"], "created": package["console"]["created"], "exited": "0"}
assert actual["state"] == "UNKNOWN_NO_RETRY" and actual["issue"] == "V895_DIAGNOSTIC_EXIT_OR_STDERR"
assert intent["diagnostic_start_max"] == actual["diagnostic_starts"] == 1
assert intent["formal_native_starts"] == actual["formal_native_starts"] == actual["automatic_retries"] == 0
assert actual["formal_native_remaining"] == 1 and actual["child_receipt"] is None
actor = actual["direct_original"]
assert actor["stdout_eof"] is actor["stderr_eof"] is actor["original_close_returned"] is True
assert actor["exit_code"] == 2 and actor["birth"]["exited"] == "0"
assert actor["birth"]["pid"] == actor["terminal"]["pid"] and actor["birth"]["created"] == actor["terminal"]["created"]
assert int(actor["terminal"]["exited"]) > int(actor["terminal"]["created"])
streams = {name: base64.b64decode(actor[name + "_base64"], validate=True) for name in ("stdout", "stderr")}
assert streams["stdout"] == b""
child = json.loads(streams["stderr"])
assert child == {"state": "UNKNOWN_NO_RETRY", "issue": "V895_CLOSURE_OR_CREATION_COUNT"}
assert fixture_dir.is_dir()
try:
    list(fixture_dir.iterdir())
except PermissionError as exc:
    inventory = {"state": "UNOBSERVED_FROM_CURRENT_CALLER", "winerror": exc.winerror}
else:
    inventory = {"state": "DIRECTORY_ENUMERATION_ACCESSIBLE_METADATA_ONLY"}

sdk, sdk_ref = module("_g2_v898_budget", cfg["protected"]["WindowsHostSDK"])
candidate, source_ref = module("_g2_v898_fixture", {"path": str(here / "observe_fixture_handoff.py"),
    "sha256": "764a11b361f129382627b13da8fee9bbc8265766fb7e7f31e05d69578f5065f1"})
limits = sdk.default_limits()
limits["R3"]["handles"] = 32
limits["R4"]["files"] = 3
budget = sdk.new_budget(limits)
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
make_event = kernel.CreateEventW
make_event.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR)
make_event.restype = wintypes.HANDLE
close = kernel.CloseHandle
close.argtypes = (wintypes.HANDLE,)
close.restype = wintypes.BOOL
api = SimpleNamespace(budget=budget, CloseHandle=close)

def event(stack, label):
    return stack.enter_context(sdk.OwnedHandle(api, make_event(None, False, False, None), label))

def rejection(expected, before, after, retained):
    try:
        candidate.require_fixture_closure(before, after, retained)
    except ValueError as error:
        assert str(error) == expected
        return str(error)
    raise AssertionError(expected)

with ExitStack() as outer:
    parents = [event(outer, "baseline_" + str(index)) for index in range(7)]
    before = budget.snapshot()
    with ExitStack() as inner:
        children = [event(inner, "scope_" + str(index)) for index in range(5)]
        for _ in range(3):
            budget.creation("files")
        at_peak = budget.live_handles
    after = budget.snapshot()
    assert all(not handle.closed for handle in parents)
    assert all(handle.closed for handle in children)
    assert before["live_handles"] == after["live_handles"] == 7 and at_peak == 12
    assert after["created_files"] - before["created_files"] == 3
    legacy_accepts = (after["live_handles"] == 0 and not budget.retained
                      and after["created_files"] - before["created_files"] == 3)
    assert not legacy_accepts
    candidate.require_fixture_closure(before, after, budget.retained)
    with ExitStack() as extra:
        pending = event(extra, "not_closed_at_scope_end_control")
        try_after = budget.snapshot()
        assert not pending.closed and try_after["live_handles"] == 8
        extra_handle = rejection("V898_FIXTURE_SCOPE_CLOSE", before, try_after, budget.retained)
    missing_create = rejection("V898_FIXTURE_CREATION_COUNT", before,
                               {**after, "created_files": after["created_files"] - 1}, budget.retained)
    retained_flag = rejection("V898_FIXTURE_SCOPE_CLOSE", before, after, [pending])
assert all(handle.closed for handle in parents) and budget.live_handles == 0 and not budget.retained

stream_refs = {}
for name, data in streams.items():
    out = here / ("V895." + name + ".raw")
    save_or_verify(out, data)
    stream_refs[name] = read(out)[0]
summary = {
    "schema": "g2-v898-nested-custody-accounting/1",
    "state": "PASS_LOCAL_HANDLE_ACCOUNTING_CONTROLS",
    "frozen_package": package_ref, "V895_intent": intent_ref, "V895_terminal": actual_ref,
    "V895_streams": stream_refs, "V895_process": actor["terminal"], "V895_exit": actor["exit_code"],
    "V895_original_close_returned": True, "V895_dual_EOF": True, "V895_stream_request_bytes": actor["stream_request_bytes"],
    "V895_issue": child["issue"], "V895_state": actual["state"], "V895_diagnostic_starts": actual["diagnostic_starts"],
    "V895_diagnostic_remaining": 0, "V895_fixture_physical_inventory": inventory,
    "source": source_ref, "budget_source": sdk_ref,
    "selected_real_handle_control": {"entry": before["live_handles"], "peak": at_peak, "inner_exit": after["live_handles"],
        "outer_exit": budget.live_handles, "legacy_accepts": legacy_accepts, "revised_accepts": True,
        "extra_live_handle": extra_handle, "selected_close_returns": 13},
    "counter_only_controls": {"mocked_creations": after["created_files"] - before["created_files"],
                              "missing_create": missing_create, "retained_flag": retained_flag},
    "new_site_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1, "automatic_retries": 0}
report = here / "fixture_accounting.controls.actual.json"
save_or_verify(report, (json.dumps(summary, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print(json.dumps({name: summary[name] for name in ("state", "V895_fixture_physical_inventory", "selected_real_handle_control", "counter_only_controls")}))

