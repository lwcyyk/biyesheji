"""Hold and hash 21 system sources while a child compares its loaded images."""
import ctypes
import hashlib
import json
import os
import subprocess
import sys
import threading
import types
from ctypes import wintypes as w
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parent
expected_path = base / "R56_SYSTEM_IMAGE_GUARDED_HASH_COMPONENT_V1" / "actual.json"
sdk_path = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
child_path = here / "child.py"
for name in ("journal.jsonl", "actual.json", "child.stdout.raw", "child.stderr.raw", "sdk_events.json"):
    if (here / name).exists():
        raise RuntimeError("IMAGE_COMPONENT_ALREADY_ATTEMPTED")
expected_raw = expected_path.read_bytes()
assert hashlib.sha256(expected_raw).hexdigest() == "87446a14591083ea02e32b272b2e4a09b7f2fd4173ed7e7ee850adc9d44841f8"
expected = json.loads(expected_raw)
assert expected["state"] == "PASS_GUARDED_HASH_SAMPLE" and len(expected["objects"]) == 21
child_raw = child_path.read_bytes()
assert len(child_raw) == 5557 and hashlib.sha256(child_raw).hexdigest() == "bca8f7d50111f5c72a90b47df02466e9ec9965c356faecbec97c4972e50aa843"
sdk_raw = sdk_path.read_bytes()
assert hashlib.sha256(sdk_raw).hexdigest() == "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
sdk = types.ModuleType("_r56_system_mapping_parent_sdk")
sdk.__file__ = str(sdk_path)
sys.modules[sdk.__name__] = sdk
exec(compile(sdk_raw, str(sdk_path), "exec"), sdk.__dict__)
api = sdk.Win32(sdk.new_budget())
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreateFileMappingW.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD, w.DWORD, w.DWORD, w.LPCWSTR]
kernel.CreateFileMappingW.restype = w.HANDLE
kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
kernel.GetProcessTimes.restype = w.BOOL
journal = (here / "journal.jsonl").open("xb", buffering=0)


def log(value):
    raw = (json.dumps(value, separators=(",", ":"), ensure_ascii=True) + "\n").encode()
    if len(raw) > 4096 or journal.write(raw) != len(raw):
        raise RuntimeError("IMAGE_COMPONENT_JOURNAL_PARTIAL")
    os.fsync(journal.fileno())


def times(handle):
    values = [w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *(ctypes.byref(x) for x in values)):
        raise ctypes.WinError(ctypes.get_last_error())
    return [str(x.dwLowDateTime | x.dwHighDateTime << 32) for x in values[:2]]


sources, sections, inherited, attempted = [], [], [], set()
ordinary = None
process, terminal, process_close_attempted = None, False, False
result = {"schema": "r56-system-image-mapping-parent/1", "state": "UNKNOWN", "sources": [],
          "formal_native_starts": 0, "credential_reads": 0, "target_main_called": False,
          "protected_writes": 0, "automatic_reruns": 0}
try:
    pseudo = types.SimpleNamespace(value=api.GetCurrentProcess())
    own_token = api.token(pseudo)
    sdk.need(own_token["user_sid"] == sdk.OWNER_SID and own_token["type"] == 1 and
             not own_token["elevated"] and not own_token["appcontainer"], "ORDINARY_COMPONENT_TOKEN")
    primary_value = w.HANDLE()
    api.budget.charge("fixture_OpenProcessToken")
    api.win(api.OpenProcessToken(pseudo.value, 10, ctypes.byref(primary_value)), "fixture source token")
    with sdk.OwnedHandle(api, primary_value.value, "fixture_primary") as primary:
        ordinary_value = w.HANDLE()
        api.budget.charge("fixture_DuplicateTokenEx")
        api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, ctypes.byref(ordinary_value)), "fixture ordinary identification")
        ordinary = sdk.OwnedHandle(api, ordinary_value.value, "fixture_ordinary")
    for row in expected["objects"]:
        path = Path(row["path"])
        source, facts = sdk.hash_and_pin(api, path, row["sha256"], require_unique_link=False)
        sources.append((source, facts))
        sdk.need(facts["identity"] == row["facts"]["identity"] and facts["bytes"] == row["facts"]["bytes"], "SYSTEM_SOURCE_IDENTITY")
        descriptor = api.descriptor(source)
        granted = api.allowed_mask(descriptor["raw"], ordinary)
        sdk.need(descriptor["sha256"] == row["descriptor_sha256"] and descriptor["protected"]
                 and descriptor["owner"] == row["owner"] and granted & 0xd0156 == 0,
                 "SYSTEM_SOURCE_AUTHORITY")
        api.budget.charge("CreateFileMappingW_readonly")
        section_value = kernel.CreateFileMappingW(source.value, None, 2, 0, 0, None)
        api.win(section_value, "readonly source section")
        section = sdk.OwnedHandle(api, section_value, "fixture_section")
        sections.append(section)
        duplicate_value = w.HANDLE()
        api.budget.charge("DuplicateHandle_section_readonly")
        current = api.GetCurrentProcess()
        api.win(api.DuplicateHandle(current, section.value, current, ctypes.byref(duplicate_value), 4, True, 0),
                "readonly inherited section")
        duplicate = sdk.OwnedHandle(api, duplicate_value.value, "fixture_inherited_section")
        inherited.append(duplicate)
        result["sources"].append({"path": str(path), "identity": facts["identity"],
                                  "bytes": facts["bytes"], "sha256": facts["sha256"],
                                  "descriptor_sha256": descriptor["sha256"]})
    sdk.need(len(sources) == len(sections) == len(inherited) == 21, "IMAGE_SOURCE_VECTOR")
    payload = json.dumps([{**row, "handle": handle.value} for row, handle in zip(result["sources"], inherited)],
                         ensure_ascii=True, separators=(",", ":")).encode()
    sdk.need(len(payload) <= 32768, "IMAGE_COMPONENT_INPUT_CAP")
    loader = ("import sys;from pathlib import Path;from _sha2 import sha256;"
              "p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(5558);f.close();"
              "assert len(b)==5557 and sha256(b).hexdigest()=='bca8f7d50111f5c72a90b47df02466e9ec9965c356faecbec97c4972e50aa843';"
              "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})")
    startup = subprocess.STARTUPINFO()
    startup.lpAttributeList = {"handle_list": [handle.value for handle in inherited]}
    log({"stage": "CHILD_CREATE_INTENT", "source_count": len(sources)})
    process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", "-c", loader, str(child_path)],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               startupinfo=startup, close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW, cwd=str(here))
    born, _ = times(process._handle)
    log({"stage": "CHILD_ORIGINAL_HELD", "pid": process.pid, "created": born})
    for handle in reversed(inherited):
        attempted.add(id(handle))
        handle.close()
    out, err = process.communicate(input=payload)
    again, ended = times(process._handle)
    sdk.need(again == born and int(ended) >= int(born) > 0, "CHILD_TERMINAL_IDENTITY")
    terminal = True
    for name, raw in (("child.stdout.raw", out), ("child.stderr.raw", err)):
        with (here / name).open("xb", buffering=0) as stream:
            stream.write(raw)
            os.fsync(stream.fileno())
    actual = json.loads(out)
    result["child"] = {"pid": process.pid, "created": born, "exited": ended, "exit_code": process.returncode,
                       "stdout_eof": process.stdout.closed, "stderr_eof": process.stderr.closed,
                       "stdout_sha256": hashlib.sha256(out).hexdigest(), "stderr_sha256": hashlib.sha256(err).hexdigest(),
                       "actual": actual}
    sdk.need(process.returncode == 0 and not err and process.stdout.closed and process.stderr.closed
             and actual["pid"] == process.pid and actual["state"] == "PASS_21_IMAGES_SAME_BACKING"
             and len(actual["rows"]) == 21 and all(
                 a["path"] == b["path"] and a["identity"] == b["identity"]
                 for a, b in zip(actual["rows"], result["sources"])),
             "CHILD_IMAGE_COMPARISON_INCOMPLETE")
    for handle, facts in sources:
        api.source_end_identity(handle, facts)
    result["guards_held_through_child_terminal"] = len(sources)
    process_close_attempted = True
    process._handle.Close()
    result["child_original_process_close_returned"] = True
    process = None
    result["state"] = "PASS_COMPONENT"
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error)[:1024]}
    if process is not None and not terminal:
        log({"stage": "CHILD_UNKNOWN_RETAINING_ALL_GUARDS", "pid": process.pid, "issue": type(error).__name__})
        threading.Event().wait()
finally:
    result["close_issues"] = []
    if process is not None and terminal and not process_close_attempted:
        process_close_attempted = True
        try:
            process._handle.Close()
            result["child_original_process_close_returned"] = True
        except BaseException as error:
            result["close_issues"].append({"name": "child_process", "issue": str(error)[:256]})
    for handle in list(reversed(inherited)) + list(reversed(sections)) + [h for h, _ in reversed(sources)] + ([ordinary] if ordinary else []):
        if handle is not None and not handle.closed and id(handle) not in attempted:
            attempted.add(id(handle))
            try:
                handle.close(tail=True)
            except BaseException as error:
                result["close_issues"].append({"name": handle.name, "issue": str(error)[:256]})
    result["budget"] = api.budget.snapshot()
    result["retained_unknown_objects"] = len(api.budget.retained)
    if result["close_issues"] or api.budget.live_handles or api.budget.retained:
        result["state"] = "UNKNOWN_CLOSE"
    events_raw = (json.dumps(api.budget.events, ensure_ascii=True, separators=(",", ":")) + "\n").encode()
    if len(events_raw) > 1048576:
        result["state"] = "UNKNOWN_EVIDENCE_CAP"
    else:
        with (here / "sdk_events.json").open("xb", buffering=0) as stream:
            stream.write(events_raw)
            os.fsync(stream.fileno())
        result["sdk_events"] = {"bytes": len(events_raw), "sha256": hashlib.sha256(events_raw).hexdigest(),
                                "rows": len(api.budget.events)}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
log({"stage": "TERMINAL", "state": result["state"]})
journal.close()
print(json.dumps({"state": result["state"], "sources": len(result["sources"]), "formal_native_starts": 0},
                 separators=(",", ":")))
raise SystemExit(0 if result["state"] == "PASS_COMPONENT" else 1)
