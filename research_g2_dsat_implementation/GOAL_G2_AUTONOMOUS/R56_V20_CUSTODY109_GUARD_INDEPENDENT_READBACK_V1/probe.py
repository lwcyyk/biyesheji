"""Independently read back the newly published runtime using real object handles."""
import ctypes
import datetime
import hashlib
import importlib.util
import json
import os
import sys
import time
import types
from ctypes import wintypes as w
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parent
root_source = base / "R56_BOUNDED_INITIAL_READ_CANDIDATE_V2" / "root_provider.py"
sdk_path = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
publication = base / "R56_V20_CUSTODY109_GUARD_PROTECTED_PUBLICATION_V1"
plan_raw = (publication / "plan.json").read_bytes()
assert hashlib.sha256(plan_raw).hexdigest() == "51de891c410a2c5a8710dde7fbf57b643d9517a19324eb3830122648e66f3126"
publisher_raw = (publication / "publication.actual.json").read_bytes()
assert hashlib.sha256(publisher_raw).hexdigest() == "16bdbc2b54b54a2f346bdafd776f5fa08cf7150a267e8ec8004bb23e85cb42c9"
plan, published = json.loads(plan_raw), json.loads(publisher_raw)
assert published["state"] == "PREPARED_READONLY_RUNTIME_TREE" and len(plan["source_files"]) == 1
output = here / "actual.json"
assert not output.exists()
assert hashlib.sha256(root_source.read_bytes()).hexdigest() == "9844feabb5b36698d974e91101f1ae6f24a0694903575627ecc53b90490f7ea5"
sdk_raw = sdk_path.read_bytes()
assert len(sdk_raw) == 187148 and hashlib.sha256(sdk_raw).hexdigest() == "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
spec = importlib.util.spec_from_file_location("_r56_access_fixture", root_source)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
module.runtime()
assert sys.executable == module.PYTHON and os.name == "nt"

k = ctypes.WinDLL("kernel32", use_last_error=True)
a = ctypes.WinDLL("advapi32", use_last_error=True)


def bind(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = result, list(args)
    return fn


open_process = bind(k, "OpenProcess", w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
close_handle = bind(k, "CloseHandle", w.BOOL, w.HANDLE)
wait = bind(k, "WaitForSingleObject", w.DWORD, w.HANDLE, w.DWORD)
times = bind(k, "GetProcessTimes", w.BOOL, w.HANDLE, *([ctypes.POINTER(w.FILETIME)] * 4))
open_token = bind(a, "OpenProcessToken", w.BOOL, w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE))
token_info = bind(a, "GetTokenInformation", w.BOOL, w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD))
duplicate = bind(a, "DuplicateTokenEx", w.BOOL, w.HANDLE, w.DWORD, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.POINTER(w.HANDLE))


def check(value, stage):
    if not value:
        raise OSError(ctypes.get_last_error(), stage)


limits = {key: 10000 for key in ("io", "win32", "clocks", "control", "directories", "pipe_hint")}
limits.update(read_bytes=33554432, payload=2097152, handles=16)
budget = module.RootBudget(limits, time.monotonic())
counter = {"calls": 0, "read_bytes": 0}
native = types.SimpleNamespace(handles=set(), calls={})
protection = module.Protection.__new__(module.Protection)
protection.sdk = module.loaded(sdk_raw, sdk_path, "_r56_access_fixture_sdk_" + str(os.getpid()))
protection.ledger = module.Bridge(budget, counter, native, {"handles": 16})
protection.api = protection.sdk.Win32(protection.ledger)
protection.records = []
raw_handles, object_handle, ordinary = [], None, None
result = {"schema": "r56-root-source-independent-readback/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "scope": "PUBLISHED_ROOT_SOURCE_READ_ONLY", "pid": 7764,
          "expected_creation": "134401724923287145", "objects": [], "credential_reads": 0,
          "impersonation_calls": 0, "protected_writes": 0, "formal_native_starts": 0}
try:
    process = open_process(0x101000, False, result["pid"])
    check(process, "OpenProcess")
    raw_handles.append((process, "process"))
    check(wait(process, 0) == 258, "PROCESS_NOT_LIVE")
    stamps = [w.FILETIME() for _ in range(4)]
    check(times(process, *(ctypes.byref(x) for x in stamps)), "GetProcessTimes")
    result["creation"] = str(stamps[0].dwLowDateTime | stamps[0].dwHighDateTime << 32)
    if result["creation"] != result["expected_creation"]:
        raise RuntimeError("PROCESS_IDENTITY_MISMATCH")
    observed_process = types.SimpleNamespace(value=process)
    fingerprint = protection.api.fingerprint(observed_process, expected_pid=result["pid"])
    token_facts = protection.api.token(observed_process)
    result["process_binding"] = {"image": fingerprint["image"], "in_job": fingerprint["in_job"],
        "owner_matches_sdk": token_facts["user_sid"] == protection.sdk.OWNER_SID,
        "type": token_facts["type"], "elevated": token_facts["elevated"],
        "appcontainer": token_facts["appcontainer"]}
    if not (fingerprint["created"] == int(result["creation"]) and not fingerprint["in_job"]
            and Path(fingerprint["image"]) == Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
            and result["process_binding"]["owner_matches_sdk"] and token_facts["type"] == 1
            and token_facts["elevated"] == 1 and not token_facts["appcontainer"]):
        raise RuntimeError("CONSOLE_TOKEN_NOT_QUALIFIED_FOR_FIXTURE")
    primary, linked, number = w.HANDLE(), w.HANDLE(), w.DWORD()
    check(open_token(process, 8, ctypes.byref(primary)), "OpenProcessToken")
    raw_handles.append((primary, "primary"))
    check(token_info(primary, 19, ctypes.byref(linked), ctypes.sizeof(linked), ctypes.byref(number)), "TokenLinkedToken")
    check(linked.value and number.value == ctypes.sizeof(linked), "TOKEN_LINKED_INVALID")
    raw_handles.append((linked, "linked"))
    duplicate_value = w.HANDLE()
    check(duplicate(linked, 8, None, 1, 2, ctypes.byref(duplicate_value)), "DuplicateTokenEx")
    ordinary = protection.sdk.OwnedHandle(protection.api, duplicate_value.value, "ordinary_access_check_token")
    protection.ordinary = ordinary
    directory_rows = {row["path"].casefold(): row for row in published["directories"]}
    file_rows = {row["relative"].casefold(): row for row in published["files"]}
    if len(directory_rows) != 1 or len(file_rows) != 1 or len(plan["directories"]) != 1:
        raise RuntimeError("PUBLICATION_RECORD_SHAPE")
    expected_children = {str(Path(value)).casefold(): {} for value in plan["directories"]}
    root = Path(plan["target_root"])
    for value in plan["directories"]:
        path = Path(value)
        if path != root:
            expected_children[str(path.parent).casefold()][path.name.casefold()] = "DIRECTORY"
        object_handle = protection.api.open(path, 0x120081, directory=True, share=3)
        facts = module.Protection.protected(protection, object_handle, path, True)
        if facts["identity"] != directory_rows[str(path).casefold()]["identity"]:
            raise RuntimeError("PUBLISHED_DIRECTORY_IDENTITY")
        result["objects"].append({"path": str(path), "facts": facts, "protection": dict(protection.records[-1])})
        object_handle.close()
        object_handle = None
    for row in plan["source_files"]:
        path, previous = Path(row["target"]), file_rows[row["relative"].casefold()]
        expected_children[str(path.parent).casefold()][path.name.casefold()] = "FILE"
        object_handle = protection.api.open(path, 0x80020080, share=1)
        facts = module.Protection.protected(protection, object_handle, path, False)
        if facts["identity"] != previous["identity"] or facts["bytes"] != row["bytes"]:
            raise RuntimeError("PUBLISHED_FILE_IDENTITY")
        digest, remaining = hashlib.sha256(), row["bytes"]
        while remaining:
            size = min(65536, remaining)
            part = protection.api.read(object_handle, size)
            if len(part) != size:
                raise RuntimeError("PUBLISHED_FILE_SHORT_READ")
            digest.update(part)
            remaining -= len(part)
        if protection.api.read(object_handle, 1) != b"" or digest.hexdigest() != row["sha256"]:
            raise RuntimeError("PUBLISHED_FILE_DIGEST")
        protection.api.source_end_identity(object_handle, facts)
        result["objects"].append({"path": str(path), "facts": facts, "protection": dict(protection.records[-1]),
                                  "sha256": digest.hexdigest(), "eof": True})
        object_handle.close()
        object_handle = None
    result["directory_listings"] = []
    for value in plan["directories"]:
        path = Path(value)
        found = {}
        with os.scandir(path) as entries:
            for entry in entries:
                if entry.is_symlink():
                    raise RuntimeError("PUBLISHED_NAMESPACE_LINK")
                kind = "DIRECTORY" if entry.is_dir(follow_symlinks=False) else "FILE" if entry.is_file(follow_symlinks=False) else "OTHER"
                found[entry.name.casefold()] = kind
        if found != expected_children[str(path).casefold()]:
            raise RuntimeError("PUBLISHED_NAMESPACE_MISMATCH")
        result["directory_listings"].append({"path": str(path), "entries": len(found), "matches": True})
    result["process_still_live"] = wait(process, 0) == 258
    result["state"] = ("PASS" if len(result["objects"]) == 2 and len(result["directory_listings"]) == 1
                       and result["process_still_live"] else "FAIL_CONDITION")
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error), "winerror": getattr(error, "winerror", None)}
finally:
    result["close_issues"] = []
    for handle, name in ((object_handle, "object"), (ordinary, "ordinary")):
        if handle is not None and not handle.closed:
            try:
                handle.close(tail=True)
            except BaseException as error:
                result["close_issues"].append({"name": name, "issue": str(error)})
    result["raw_closes"] = []
    for handle, name in reversed(raw_handles):
        ok = bool(close_handle(handle))
        result["raw_closes"].append({"name": name, "returned": ok, "error": None if ok else ctypes.get_last_error()})
    result["budget"] = dict(budget.used)
    result["counter"] = dict(counter)
    result["sdk_events"] = list(protection.ledger.events)
    result["tracked_live_handles"] = protection.ledger.live_handles
    result["tracked_retained_handles"] = len(protection.ledger.retained)
    if result["close_issues"] or any(not row["returned"] for row in result["raw_closes"]) or protection.ledger.live_handles or protection.ledger.retained:
        result["state"] = "UNKNOWN_CLOSE"
with output.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps(result, separators=(",", ":")))
