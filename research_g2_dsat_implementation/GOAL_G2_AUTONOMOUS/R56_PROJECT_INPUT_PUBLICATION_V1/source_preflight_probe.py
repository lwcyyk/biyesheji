"""Read-only 88-file source guard and actual publisher rewind component."""
import ast
import ctypes
import hashlib
import json
import os
import sys
import types
from pathlib import Path

here = Path(__file__).resolve().parent
output = here / "source_preflight.actual.json"
assert not output.exists()
plan_raw = (here / "plan.json").read_bytes()
assert hashlib.sha256(plan_raw).hexdigest() == "14d9f69ac5090e7f6cd44d25009a2ae2ec709f01f0ff7ad416e46ed36f260571"
plan = json.loads(plan_raw)
publisher_raw = (here / "publish.py").read_bytes()
assert hashlib.sha256(publisher_raw).hexdigest() == "288aaa9746d524798c75e90dea6a719dc53494e2fcb8e3be7599f0a8bfd4f49b"
sdk_path = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
sdk_raw = sdk_path.read_bytes()
assert hashlib.sha256(sdk_raw).hexdigest() == "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
sdk = types.ModuleType("_r56_source_preflight_sdk")
sdk.__file__ = str(sdk_path)
sys.modules[sdk.__name__] = sdk
exec(compile(sdk_raw, str(sdk_path), "exec"), sdk.__dict__)
limits = sdk.default_limits()
api = sdk.Win32(sdk.new_budget(limits))
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.SetFilePointerEx.argtypes = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_void_p, ctypes.c_uint32]
kernel.SetFilePointerEx.restype = ctypes.c_int32
tree = ast.parse(publisher_raw)
rewind = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "rewind")
env = {"api": api, "kernel": kernel, "ctypes": ctypes}
exec(compile(ast.Module(body=[rewind], type_ignores=[]), "<publisher rewind>", "exec"), env)
held, rows = [], []
result = {"schema": "r56-publication-source-preflight/1", "state": "UNKNOWN", "files": rows,
          "formal_native_starts": 0, "target_created": False, "credential_reads": 0}
try:
    for row in plan["source_files"]:
        handle, facts = sdk.hash_and_pin(api, Path(row["source"]), row["sha256"], require_unique_link=False)
        held.append((handle, facts))
        sdk.need(facts["bytes"] == row["bytes"], "SOURCE_LENGTH")
        env["rewind"](handle)
        offset = ctypes.c_int64(-1)
        api.budget.charge("SetFilePointerEx_fixture_observe")
        sdk.need(kernel.SetFilePointerEx(handle.value, 0, ctypes.byref(offset), 1), "SOURCE_OFFSET_QUERY")
        sdk.need(offset.value == 0, "SOURCE_REWIND_NOT_ZERO")
        standard = sdk.FileStandardInfo()
        api.budget.charge("fixture_source_link_count", read=ctypes.sizeof(standard))
        api.win(api.GetFileInformationByHandleEx(handle.value, 1, ctypes.byref(standard), ctypes.sizeof(standard)), "source link count")
        sdk.need(not standard.pending_delete and not standard.directory and standard.links >= 1, "SOURCE_LINK_STATE")
        rows.append({"relative": row["relative"], "identity": facts["identity"],
                     "bytes": facts["bytes"], "sha256": facts["sha256"], "rewind_offset": offset.value,
                     "links": int(standard.links)})
    for handle, facts in held:
        api.source_end_identity(handle, facts)
    result["state"] = "PASS" if len(rows) == 3 and len(held) == 3 else "INCOMPLETE"
    result["held_during_recheck"] = len(held)
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error)}
finally:
    result["close_issues"] = []
    for handle, _ in reversed(held):
        if not handle.closed:
            try:
                handle.close(tail=True)
            except BaseException as error:
                result["close_issues"].append(type(error).__name__)
    result["budget"] = api.budget.snapshot()
    result["request_account"] = api.budget.request_account()
    result["retained_unknown_objects"] = len(api.budget.retained)
    if result["close_issues"] or api.budget.live_handles or api.budget.retained:
        result["state"] = "UNKNOWN_CLOSE"
with output.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({k: v for k, v in result.items() if k != "files"}, separators=(",", ":")))
