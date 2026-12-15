"""Hash and hold known system source paths while allowing their observed links."""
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
census_raw = (base / "R56_ROLE_IMPORT_CENSUS_COMPONENT_V1" / "outer.json").read_bytes()
plan_raw = (base / "R56_RUNTIME_PUBLICATION_V1" / "plan.json").read_bytes()
assert hashlib.sha256(census_raw).hexdigest() == "9f7fb31e25744f938a3bbe8a17ec35f1309d32e7d7b546f05c8c04be0ee995d9"
assert hashlib.sha256(plan_raw).hexdigest() == "1ae081f0af13dcfc8dded99302aefb8e1cb3e55ec9bcf1f9e2b08a43dcc4c00f"
census, runtime_plan = json.loads(census_raw), json.loads(plan_raw)
runtime_paths = {row["target"].casefold() for row in runtime_plan["source_files"]}
role = next(row for row in census["rows"] if row["role"] == "ROOT")
system_paths = sorted({row["path"] for row in role["actual"]["images"] if row["path"].casefold() not in runtime_paths}, key=str.casefold)
assert len(system_paths) == 21
metadata_raw = (base / "R56_SYSTEM_IMAGE_AUTHORITY_COMPONENT_V1" / "actual.json").read_bytes()
assert hashlib.sha256(metadata_raw).hexdigest() == "9bb954a9dbbd07cd0c1c64285df75808bc5fad195adf1804357fd715db99d1c7"
metadata = json.loads(metadata_raw)
expected_objects = {row["path"].casefold(): row for row in metadata["objects"]}
assert metadata["state"] == "COMPLETE_METADATA" and len(expected_objects) == 21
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
limits.update(read_bytes=33554432, payload=2097152, handles=32)
budget = module.RootBudget(limits, time.monotonic())
counter = {"calls": 0, "read_bytes": 0}
native = types.SimpleNamespace(handles=set(), calls={})
protection = module.Protection.__new__(module.Protection)
protection.sdk = module.loaded(sdk_raw, sdk_path, "_r56_access_fixture_sdk_" + str(os.getpid()))
protection.ledger = module.Bridge(budget, counter, native, {"handles": 32})
protection.api = protection.sdk.Win32(protection.ledger)
protection.records = []
raw_handles, held, ordinary = [], [], None
result = {"schema": "r56-system-image-guarded-hash/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "scope": "CURRENT_SYSTEM_PATHS_SAME_HANDLE_HASH_AND_HOLD", "pid": 7764,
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
    for text in system_paths:
        path = Path(text)
        object_handle, pin = protection.sdk.hash_and_pin(protection.api, path, require_unique_link=False)
        held.append((object_handle, pin))
        facts = protection.api.identity(object_handle, path, require_unique_link=False)
        standard = protection.sdk.FileStandardInfo()
        protection.ledger.charge("sample_file_link_state", read=ctypes.sizeof(standard))
        protection.api.win(protection.api.GetFileInformationByHandleEx(object_handle.value, 1,
            ctypes.byref(standard), ctypes.sizeof(standard)), "system image standard information")
        descriptor = protection.api.descriptor(object_handle)
        granted = protection.api.allowed_mask(descriptor["raw"], ordinary)
        owner_allowed = descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544", protection.sdk.TRUSTED_INSTALLER_SID)
        authority = owner_allowed and descriptor["protected"] and not (granted & module.MUTATION)
        unique = standard.links == 1
        previous = expected_objects[str(path).casefold()]
        if (facts["identity"] != previous["facts"]["identity"] or facts["bytes"] != previous["facts"]["bytes"]
                or pin["identity"] != facts["identity"] or standard.links != 2 or not authority):
            raise RuntimeError("SYSTEM_IMAGE_OBJECT_OR_AUTHORITY_CHANGED")
        result["objects"].append({"path": str(path), "facts": facts, "links": int(standard.links),
            "pending_delete": bool(standard.pending_delete), "owner": descriptor["owner"],
            "owner_allowed": owner_allowed, "dacl_protected": descriptor["protected"],
            "ordinary_maximum": granted, "descriptor_sha256": descriptor["sha256"],
            "authority_predicate": bool(authority), "unique_link_predicate": bool(unique),
            "combined_current_gate": bool(authority and unique), "sha256": pin["sha256"]})
    for object_handle, pin in held:
        protection.api.source_end_identity(object_handle, pin)
    result["held_during_final_recheck"] = len(held)
    result["process_still_live"] = wait(process, 0) == 258
    result["state"] = "PASS_GUARDED_HASH_SAMPLE" if len(result["objects"]) == 21 and result["process_still_live"] else "INCOMPLETE"
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error), "winerror": getattr(error, "winerror", None)}
finally:
    result["close_issues"] = []
    for handle, name in [(h, "object") for h, _ in reversed(held)] + [(ordinary, "ordinary")]:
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
