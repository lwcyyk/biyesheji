"""One nonformal four-role image-mapping check with native-held sections."""
import ast
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
GUARD = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_NATIVE_GUARD_V5\guard_fixture.exe")
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
PAYLOAD = HERE / "child_payload.py.txt"
HELD_ROWS = HERE / "held_rows.json"
SNAPSHOT_SOURCE = GOAL / "R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1" / "supervisor_v2.py.txt"
build = json.loads((HERE / "build_actual.json").read_text(encoding="utf-8"))
assert str(GUARD) == build["protected_binary_path"]
payload_raw = PAYLOAD.read_bytes()
assert hashlib.sha256(payload_raw).hexdigest() == build["child_payload_sha256"]
held_raw = HELD_ROWS.read_bytes()
assert hashlib.sha256(held_raw).hexdigest() == build["held_rows_sha256"]
held_rows = json.loads(held_raw)
assert len(held_rows) == 92 and len({row["path"].casefold() for row in held_rows}) == 92
assert hashlib.sha256(TARGET.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
raw = SNAPSHOT_SOURCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "22e31899ab42c762979a55887fc02c72ce7a89466619b4247f87abe1e9e8fd2b"
tree = ast.parse(raw)
snapshot_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "snapshot")
condition_nodes = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and
                   ast.unparse(n.targets[0]) in ("terminal_image_ok", "result['same_original_identity']")]
assert len(condition_nodes) == 2
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
k.GetProcessTimes.restype = wintypes.BOOL
k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
k.QueryFullProcessImageNameW.restype = wintypes.BOOL
k.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
k.IsProcessInJob.restype = wintypes.BOOL
k.GetCurrentProcess.argtypes = []
k.GetCurrentProcess.restype = wintypes.HANDLE
k.DuplicateHandle.argtypes = [wintypes.HANDLE, wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.HANDLE),
                              wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
k.DuplicateHandle.restype = wintypes.BOOL
k.CloseHandle.argtypes = [wintypes.HANDLE]
k.CloseHandle.restype = wintypes.BOOL
k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                          wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
k.CreateFileW.restype = wintypes.HANDLE
k.GetFileInformationByHandleEx.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
k.GetFileInformationByHandleEx.restype = wintypes.BOOL
k.ReadFile.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
k.ReadFile.restype = wintypes.BOOL
k.CreateFileMappingW.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                                wintypes.DWORD, wintypes.LPCWSTR]
k.CreateFileMappingW.restype = wintypes.HANDLE
exec(compile(ast.fix_missing_locations(ast.Module(body=[snapshot_node], type_ignores=[])), "<v2-snapshot>", "exec"))
condition_code = compile(ast.fix_missing_locations(ast.Module(body=condition_nodes, type_ignores=[])), "<v2-condition>", "exec")

def same(process, handle, initial, terminal, executable):
    environment = {"starts": initial, "ends": terminal, "process": process, "original_handle": handle,
                   "original_handle_value": int(handle), "PYTHON": executable, "result": {}}
    exec(condition_code, environment)
    return environment["result"]["same_original_identity"]

def save_raw(name, data):
    with (HERE / name).open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

class FileIdInfo(ctypes.Structure):
    _fields_ = [("volume", ctypes.c_uint64), ("file_id", ctypes.c_ubyte * 16)]

class FileStandardInfo(ctypes.Structure):
    _fields_ = [("allocation", ctypes.c_int64), ("length", ctypes.c_int64), ("links", wintypes.DWORD),
                ("delete_pending", ctypes.c_ubyte), ("directory", ctypes.c_ubyte)]

class FileTagInfo(ctypes.Structure):
    _fields_ = [("attributes", wintypes.DWORD), ("tag", wintypes.DWORD)]

assert (ctypes.sizeof(FileIdInfo), ctypes.sizeof(FileStandardInfo), ctypes.sizeof(FileTagInfo)) == (24, 24, 8)
pin_cost = {"calls": 0, "read_requests": 0}

def pin_charge(request=0):
    if pin_cost["calls"] + 1 > 100 or pin_cost["read_requests"] + request > 2097152:
        raise RuntimeError("SELF_PIN_LIMIT")
    pin_cost["calls"] += 1
    pin_cost["read_requests"] += request

def pinned_metadata(handle):
    ident, standard, tag = FileIdInfo(), FileStandardInfo(), FileTagInfo()
    for info_class, item in ((18, ident), (1, standard), (9, tag)):
        pin_charge(ctypes.sizeof(item))
        if not k.GetFileInformationByHandleEx(handle, info_class, ctypes.byref(item), ctypes.sizeof(item)):
            raise OSError(ctypes.get_last_error(), "SELF_PIN_METADATA")
    if standard.length < 0 or standard.links != 1 or standard.delete_pending or standard.directory or tag.attributes & 0x400:
        raise RuntimeError("SELF_PIN_SHAPE")
    return {"identity": f"{ident.volume:016x}" + bytes(ident.file_id).hex(), "bytes": standard.length}

def pinned_digest(handle, length):
    digest, remaining = hashlib.sha256(), length
    while remaining:
        request = min(65536, remaining)
        buffer, received = ctypes.create_string_buffer(request), wintypes.DWORD()
        pin_charge(request)
        if not k.ReadFile(handle, buffer, request, ctypes.byref(received), None) or received.value != request:
            raise OSError(ctypes.get_last_error(), "SELF_PIN_READ")
        digest.update(buffer.raw[:received.value])
        remaining -= received.value
    byte, received = ctypes.create_string_buffer(1), wintypes.DWORD()
    pin_charge(1)
    if not k.ReadFile(handle, byte, 1, ctypes.byref(received), None) or received.value != 0:
        raise RuntimeError("SELF_PIN_EOF")
    return digest.hexdigest()

for name in ("launch.slot", "events.jsonl", "actual.json", "guard.ready.raw", "guard.stdout.raw", "guard.stderr.raw"):
    assert not (HERE / name).exists()
with (HERE / "launch.slot").open("xb") as slot:
    slot.write(b"ONE_GUARD_AND_FOUR_ROLE_FIXTURE_ATTEMPT\n")
    slot.flush()
    os.fsync(slot.fileno())
events = (HERE / "events.jsonl").open("x", encoding="utf-8", newline="\n")
def event(stage, **details):
    row = {"stage": stage, "monotonic_ns": time.monotonic_ns(), **details}
    events.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")
    events.flush()
    os.fsync(events.fileno())

result = {"schema": "r56-native-guard-v5-self-mapping-fixture/1", "state": "UNKNOWN", "guard_starts": 0,
          "formal_native_starts": 0, "formal_admission_calls": 0, "historical_w_workload_retried": False,
          "roles": {}, "issues": [], "duplicate_calls": 0, "duplicate_closes": 0}
guard = child = None
guard_handle = None
pinned_file = pinned_section = self_duplicate = None
duplicate_handles = []
duplicate_close_unknown = False
duplication_unknown = False
creation_pending = False
ready = False

def close_duplicates():
    global duplicate_close_unknown
    while duplicate_handles:
        value = duplicate_handles[-1]
        if not k.CloseHandle(wintypes.HANDLE(value)):
            duplicate_close_unknown = True
            raise OSError(ctypes.get_last_error(), "DUPLICATE_CLOSE_UNKNOWN")
        result["duplicate_closes"] += 1
        duplicate_handles.pop()
try:
    event("GUARD_PIN_ISSUED")
    pin_charge()
    pinned_file = k.CreateFileW(str(GUARD), 0x80020080, 1, None, 3, 0x00200000, None)
    if not pinned_file or pinned_file == ctypes.c_void_p(-1).value:
        pinned_file = None
        raise OSError(ctypes.get_last_error(), "SELF_PIN_OPEN")
    first_pin = pinned_metadata(pinned_file)
    if first_pin != {"identity": build["protected_binary_identity"], "bytes": build["binary_bytes"]}:
        raise RuntimeError("SELF_PIN_IDENTITY")
    source_sha = pinned_digest(pinned_file, first_pin["bytes"])
    if source_sha != build["binary_sha256"] or pinned_metadata(pinned_file) != first_pin:
        raise RuntimeError("SELF_PIN_DIGEST_OR_STABILITY")
    pin_charge()
    pinned_section = k.CreateFileMappingW(pinned_file, None, 2, 0, 0, None)
    if not pinned_section:
        raise OSError(ctypes.get_last_error(), "SELF_PIN_SECTION")
    duplicate = wintypes.HANDLE()
    pin_charge()
    if not k.DuplicateHandle(k.GetCurrentProcess(), pinned_section, k.GetCurrentProcess(),
                             ctypes.byref(duplicate), 4, True, 0) or not duplicate.value:
        duplication_unknown = True
        raise OSError(ctypes.get_last_error(), "SELF_SECTION_DUPLICATE_UNKNOWN")
    self_duplicate = int(duplicate.value)
    result["guard_source_pin_initial"] = {**first_pin, "sha256": source_sha, "eof": True,
                                          "read_only_section_created": True}
    event("GUARD_SELF_PINNED", identity=first_pin["identity"], bytes=first_pin["bytes"])
    event("GUARD_CREATE_ISSUED")
    result["guard_starts"] = 1
    startup = subprocess.STARTUPINFO()
    startup.lpAttributeList = {"handle_list": [self_duplicate]}
    creation_pending = True
    guard = subprocess.Popen([str(GUARD), "--fixture-only", "--self-section", str(self_duplicate)],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             close_fds=True, startupinfo=startup)
    guard_handle = guard._handle
    creation_pending = False
    pin_charge()
    if not k.CloseHandle(wintypes.HANDLE(self_duplicate)):
        duplication_unknown = True
        raise OSError(ctypes.get_last_error(), "SELF_DUPLICATE_CLOSE_UNKNOWN")
    self_duplicate = None
    result["self_duplicate_close_returned"] = True
    guard_initial = snapshot(guard)
    result["guard_initial"] = guard_initial
    event("GUARD_CREATED", pid=guard.pid, created=guard_initial.get("created"))
    line = guard.stdout.readline(4097)
    result["guard_ready_raw"] = save_raw("guard.ready.raw", line)
    ready_object = json.loads(line)
    sections = ready_object.get("sections", [])
    ready = (ready_object.get("phase") == "GUARDS_HELD" and ready_object.get("verified") == 92
             and type(sections) is list and len(sections) == 19 and len(set(sections)) == 19
             and all(type(value) is int and 0 < value < (1 << 64) - 1 for value in sections)
             and guard.poll() is None)
    result["guard_ready"] = ready_object
    if not ready:
        raise RuntimeError("GUARD_READY_UNKNOWN")
    event("GUARDS_HELD", verified=92, sections=19)
    payload = payload_raw.decode("utf-8")
    for role in ("ROOT", "H", "L", "W"):
        if guard.poll() is not None:
            raise RuntimeError("GUARD_TERMINATED_DURING_FIXTURE")
        event("ROLE_CREATE_ISSUED", role=role)
        for source in sections:
            duplicate = wintypes.HANDLE()
            result["duplicate_calls"] += 1
            if not k.DuplicateHandle(wintypes.HANDLE(int(guard_handle)), wintypes.HANDLE(source),
                                     k.GetCurrentProcess(), ctypes.byref(duplicate), 4, True, 0):
                duplication_unknown = True
                raise OSError(ctypes.get_last_error(), "SECTION_DUPLICATE_UNKNOWN")
            if not duplicate.value:
                duplication_unknown = True
                raise RuntimeError("SECTION_DUPLICATE_EMPTY")
            duplicate_handles.append(int(duplicate.value))
        startup = subprocess.STARTUPINFO()
        startup.lpAttributeList = {"handle_list": list(duplicate_handles)}
        wire = (json.dumps({"sections": [{"path": row["path"], "identity": row["identity"], "handle": handle}
                                        for row, handle in zip(held_rows[:19], duplicate_handles)],
                            "source_paths": [row["path"] for row in held_rows]},
                           separators=(",", ":"), ensure_ascii=True) + "\n").encode("utf-8")
        if not 0 < len(wire) <= 32768:
            raise RuntimeError("SECTION_WIRE_LIMIT")
        creation_pending = True
        child = subprocess.Popen([str(TARGET), "-I", "-S", "-B", "-X", "utf8", "-c", payload, role],
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 close_fds=True, startupinfo=startup)
        handle = child._handle
        creation_pending = False
        initial = snapshot(child)
        event("ROLE_CREATED", role=role, pid=child.pid, created=initial.get("created"))
        close_duplicates()
        timed_out = False
        try:
            stdout, stderr = child.communicate(wire, timeout=30)
        except subprocess.TimeoutExpired:
            timed_out = True
            child.terminate()
            stdout, stderr = child.communicate()
        terminal = snapshot(child)
        role_identity = same(child, handle, initial, terminal, TARGET)
        row = {"pid": child.pid, "initial": initial, "terminal": terminal, "same_original_identity": role_identity,
               "exit": child.returncode, "timeout": timed_out, "both_streams_eof": True,
               "stdout": save_raw(role + ".stdout.raw", stdout), "stderr": save_raw(role + ".stderr.raw", stderr),
               "guard_live_after_role": guard.poll() is None}
        try:
            messages = [json.loads(line) for line in stdout.splitlines()]
            mapped = [message["row"] for message in messages if message.get("phase") == "MAPPING_ROW"]
            finals = [message["result"] for message in messages if message.get("phase") == "FINAL"]
            row["mapped_rows"] = mapped
            row["worker"] = finals[0] if len(finals) == 1 else {"state": "UNKNOWN"}
        except (ValueError, UnicodeDecodeError) as error:
            row["mapped_rows"] = []
            row["worker"] = {"state": "UNKNOWN", "issue": repr(error)}
        handle.Close()
        row["original_handle_closed"] = True
        result["roles"][role] = row
        event("ROLE_TERMINAL", role=role, pid=child.pid, exit=row["exit"], same=role_identity)
        child = None
        worker = row["worker"]
        probe = worker.get("probe", {})
        coverage = worker.get("module_source_coverage", {})
        expected_images = {item["path"].casefold(): item for item in held_rows[:19]}
        mappings = row["mapped_rows"]
        mapping_ok = (len(mappings) == 19 and {item.get("path", "").casefold() for item in mappings} == set(expected_images)
                      and all(item.get("identity") == expected_images[item["path"].casefold()]["identity"]
                              and item.get("same_ntstatus") == 0 and item.get("section_access") == 4
                              and item.get("inheritance_cleared") is True and item.get("view_unmapped") is True
                              and item.get("section_closed") is True for item in mappings))
        if not (row["exit"] == 0 and not timed_out and not stderr and role_identity and row["guard_live_after_role"]
                and worker.get("state") == "PASS_SCOPED_COMPONENT" and probe.get("role") == role
                and probe.get("loader_default_closed") is True and probe.get("formal_admission_called") is False
                and probe.get("driver_main_called") is False and probe.get("driver_guard_hits") == (1 if role == "W" else 0)
                and worker.get("ctypes_loaded") is False and mapping_ok
                and worker.get("mapping", {}).get("negative_ntstatus") == 0xC00000D4
                and coverage.get("source_path_count") == 92 and coverage.get("unheld_origins") == []
                and coverage.get("relative_origins") == [] and coverage.get("existing_caches") == []):
            raise RuntimeError("ROLE_MAPPING_UNKNOWN_OR_FAIL:" + role)
    event("ALL_ROLES_TERMINAL")
except BaseException as error:
    result["issues"].append({"type": type(error).__name__, "message": str(error)[:1024]})
finally:
    if guard is None and (creation_pending or duplication_unknown):
        event("GUARD_CREATION_OR_DUPLICATION_UNKNOWN_SELF_PIN_RETAINED")
        while True:
            time.sleep(30)
    if duplicate_handles and not duplicate_close_unknown:
        try:
            close_duplicates()
        except BaseException as error:
            result["issues"].append({"stage": "DUPLICATE_CLOSE", "type": type(error).__name__})
    if child is not None:
        if child.poll() is None:
            try:
                child.terminate()
                emergency_out, emergency_err = child.communicate()
                result["emergency_stdout"] = save_raw("emergency.stdout.raw", emergency_out)
                result["emergency_stderr"] = save_raw("emergency.stderr.raw", emergency_err)
            except BaseException as error:
                result["issues"].append({"stage": "EMERGENCY_CHILD", "type": type(error).__name__})
                while child.poll() is None:
                    time.sleep(30)
        if child.poll() is not None:
            child._handle.Close()
            result["emergency_child_handle_closed"] = True
    if guard is not None and (duplicate_handles or duplicate_close_unknown or duplication_unknown or creation_pending):
        event("UNKNOWN_OWNERSHIP_GUARD_RETAINED", count=len(duplicate_handles),
              duplicate_close_unknown=duplicate_close_unknown, duplication_unknown=duplication_unknown,
              creation_pending=creation_pending)
        while guard.poll() is None:
            time.sleep(30)
    if guard is not None:
        try:
            if ready and guard.poll() is None:
                event("GUARD_RELEASE_ISSUED")
                remaining, err = guard.communicate(b"G", timeout=35)
            else:
                remaining, err = guard.communicate(timeout=35)
            result["guard_stdout"] = save_raw("guard.stdout.raw", remaining)
            result["guard_stderr"] = save_raw("guard.stderr.raw", err)
            result["guard_terminal"] = snapshot(guard)
            result["guard_exit"] = guard.returncode
            result["guard_both_streams_eof"] = True
            result["guard_same_original_identity"] = same(guard, guard_handle, guard_initial, result["guard_terminal"], GUARD)
            try:
                result["guard_final"] = json.loads(remaining)
            except (ValueError, UnicodeDecodeError) as error:
                result["guard_final"] = {"state": "UNKNOWN", "issue": repr(error)}
        except subprocess.TimeoutExpired:
            event("GUARD_TERMINAL_UNKNOWN_SAME_HANDLE_RETAINED")
            remaining, err = guard.communicate()
            result["guard_stdout"] = save_raw("guard.stdout.raw", remaining)
            result["guard_stderr"] = save_raw("guard.stderr.raw", err)
            result["issues"].append({"stage": "GUARD_WAIT", "state": "UNKNOWN"})
        except BaseException as error:
            result["issues"].append({"stage": "GUARD_FINAL", "type": type(error).__name__, "message": str(error)[:1024]})
            while guard.poll() is None:
                time.sleep(30)
        if guard.poll() is not None:
            guard_handle.Close()
            result["guard_original_handle_closed"] = True
    if pinned_file and guard is None and not creation_pending and not duplication_unknown:
        try:
            if self_duplicate:
                pin_charge()
                if not k.CloseHandle(wintypes.HANDLE(self_duplicate)):
                    raise OSError(ctypes.get_last_error(), "SELF_DUPLICATE_CLOSE_UNKNOWN")
            if pinned_section:
                pin_charge()
                if not k.CloseHandle(pinned_section):
                    raise OSError(ctypes.get_last_error(), "SELF_PIN_SECTION_CLOSE_UNKNOWN")
            pin_charge()
            if not k.CloseHandle(pinned_file):
                raise OSError(ctypes.get_last_error(), "SELF_PIN_FILE_CLOSE_UNKNOWN")
            result["precreation_pin_cleanup_returned"] = True
        except BaseException as error:
            result["issues"].append({"stage": "PRECREATION_PIN_CLEANUP", "type": type(error).__name__, "message": str(error)[:1024]})
    elif pinned_file and not duplication_unknown:
        try:
            result["guard_source_pin_final"] = pinned_metadata(pinned_file)
            expected_final = {key: result["guard_source_pin_initial"][key] for key in ("identity", "bytes")}
            if result["guard_source_pin_final"] != expected_final:
                raise RuntimeError("SELF_PIN_FINAL_MISMATCH")
            if pinned_section:
                pin_charge()
                if not k.CloseHandle(pinned_section):
                    raise OSError(ctypes.get_last_error(), "SELF_PIN_SECTION_CLOSE_UNKNOWN")
                result["guard_source_section_closed"] = True
            pin_charge()
            if not k.CloseHandle(pinned_file):
                raise OSError(ctypes.get_last_error(), "SELF_PIN_FILE_CLOSE_UNKNOWN")
            result["guard_source_file_closed"] = True
        except BaseException as error:
            result["issues"].append({"stage": "SELF_PIN_FINAL", "type": type(error).__name__, "message": str(error)[:1024]})
            event("SELF_PIN_FINAL_UNKNOWN")
    result["self_pin_cost"] = pin_cost
    final = result.get("guard_final", {})
    if (not result["issues"] and len(result["roles"]) == 4 and result.get("guard_exit") == 0
            and result.get("guard_same_original_identity") and result.get("guard_both_streams_eof")
            and result.get("guard_original_handle_closed") and final.get("state") == "PASS_SCOPED"
            and final.get("security_first") == final.get("security_final") == final.get("closed") == 92
            and final.get("sections_opened") == final.get("sections_closed") == 19
            and final.get("self_same") == 0 and final.get("self_negative") == 0xC00000D4
            and final.get("self_section_closed") == 1 and result.get("self_duplicate_close_returned")
            and result.get("guard_source_section_closed") and result.get("guard_source_file_closed")
            and result["duplicate_calls"] == result["duplicate_closes"] == 76):
        result["state"] = "PASS_SCOPED_PINNED_SELF_AND_ROLE_MAPPING"
    else:
        result["state"] = "UNKNOWN_OR_FAIL"
    event("SUPERVISION_TERMINAL", state=result["state"], roles=len(result["roles"]))
    events.close()
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "roles": len(result["roles"]), "guard_exit": result.get("guard_exit"),
                  "guard_same_original_identity": result.get("guard_same_original_identity"), "issues": result["issues"]}), flush=True)
