"""One nonformal four-role image-mapping check with native-held sections."""
import ast
import base64
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from ctypes import wintypes

EXPECTED_RECEIPT_RECORDS = [{'index': 21, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\argparse.py', 'bytes': 101155, 'sha256': '7cc582dcb3b76e2c957f78a3f74e9809d6c311d6aab7bcaa2c9954d0cbff5f30', 'identity': 'ea66413a6641093162f51b00000001000000000000000000'}, {'index': 59, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\subprocess.py', 'bytes': 88747, 'sha256': '85d29b2bf0249f5436838298c9a60ee93508b1102e9ac43b001f8a7e7ae8f375', 'identity': 'ea66413a664109319ef51b00000001000000000000000000'}, {'index': 34, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\enum.py', 'bytes': 81540, 'sha256': 'f35e542d8c4c1d2b5e910138d726fa48774925f3c4dc5462793ebcb66aa55501', 'identity': 'ea66413a6641093176f51b00000001000000000000000000'}, {'index': 41, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\ipaddress.py', 'bytes': 81414, 'sha256': 'ba8d3389ff084fcb232b48204ec04f2b3ea4bd0eadf7b18c814947d185de2c64', 'identity': 'ea66413a6641093184f51b00000001000000000000000000'}, {'index': 48, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\locale.py', 'bytes': 78599, 'sha256': '3988c5419552d5b9f0bef3695102376f79357f0f440e9cd1f32c501f966e6ef3', 'identity': 'ea66413a664109318bf51b00000001000000000000000000'}, {'index': 22, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\ast.py', 'bytes': 64452, 'sha256': 'b515c23dbbc459329d3b802a3aac742cc456d7472e66f7ed6e9dc97e40596d7d', 'identity': 'ea66413a6641093163f51b00000001000000000000000000'}, {'index': 61, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\threading.py', 'bytes': 60200, 'sha256': '846f450ae794e4aab823a163f8c71d27751148af33e91dd3de886686a4e8ebfb', 'identity': 'ea66413a66410931a0f51b00000001000000000000000000'}, {'index': 24, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\collections\\__init__.py', 'bytes': 52378, 'sha256': '7fdb04dd248ab37909f46d2085bfee56b32d7e91e49ad3a2fad99c453295659b', 'identity': 'ea66413a6641093167f51b00000001000000000000000000'}, {'index': 50, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\pathlib.py', 'bytes': 51052, 'sha256': '10ba48ae8063cfe7589436041d0d4628c05f427c7709cf8e75e486f8930cc32c', 'identity': 'ea66413a6641093191f51b00000001000000000000000000'}, {'index': 64, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\traceback.py', 'bytes': 46393, 'sha256': '2c44af2848836d9af0c7b3547469695cd22586c64274d362eafcf466af284bd6', 'identity': 'ea66413a66410931a3f51b00000001000000000000000000'}, {'index': 67, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\urllib\\parse.py', 'bytes': 45676, 'sha256': 'e6af7f475262f1de335bb2e41e26adb94d6103977cf5fe1ddc430dc6a3b1623f', 'identity': 'ea66413a66410931a7f51b00000001000000000000000000'}, {'index': 55, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\re\\_parser.py', 'bytes': 41201, 'sha256': 'a51a85b37cf3f44ba7ff25754da5f31306e4ccfa6eb3c017f9d37bdf4e770840', 'identity': 'ea66413a6641093198f51b00000001000000000000000000'}, {'index': 36, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\functools.py', 'bytes': 37940, 'sha256': 'de4a1d37c795e2a065124b5c49357893433bc6bb111b41277ccc9930ef08d4c9', 'identity': 'ea66413a6641093178f51b00000001000000000000000000'}, {'index': 26, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\contextlib.py', 'bytes': 27637, 'sha256': '8b7a477f978a8532852fd81e241c78182516bc4975d672d580a5848a76e11eb6', 'identity': 'ea66413a6641093169f51b00000001000000000000000000'}, {'index': 53, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\re\\_compiler.py', 'bytes': 26399, 'sha256': 'c75620761098a70ed75b9accef63ef2881d8abb6d4e5cbfd10074bd165eefe4d', 'identity': 'ea66413a6641093196f51b00000001000000000000000000'}, {'index': 68, 'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\warnings.py', 'bytes': 21909, 'sha256': '6405e281882932205eae641b2d31fba7776f94517a206d289465a1caffbf310e', 'identity': 'ea66413a66410931a8f51b00000001000000000000000000'}]
EXPECTED_PLAN_SHA = 'f4bb273fbb7ad9ba4b5fbc0c2bbda0e7b3d590da8e0f10febc666bba4781846a'
HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
GUARD = Path('D:\\G2-CC02-FormalHostCode-V1\\G2_R56_NATIVE_GUARD_V20_CUSTODY109_V1\\guard_fixture.exe')
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
PAYLOAD = GOAL / "R56_NATIVE_GUARD_V20_CUSTODY109_CANDIDATE_V1" / "child_payload.py.txt"
HELD_ROWS = GOAL / "R56_NATIVE_GUARD_V20_CUSTODY109_CANDIDATE_V1" / "held_rows.json"
SNAPSHOT_SOURCE = GOAL / "R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1" / "supervisor_v2.py.txt"
build = json.loads((HERE / "build_actual.json").read_text(encoding="utf-8"))
assert str(GUARD) == build["protected_binary_path"]
payload_raw = PAYLOAD.read_bytes()
assert hashlib.sha256(payload_raw).hexdigest() == build["child_payload_sha256"]
held_raw = HELD_ROWS.read_bytes()
assert hashlib.sha256(held_raw).hexdigest() == build["held_rows_sha256"]
held_rows = json.loads(held_raw)
assert len(held_rows) == 109 and len({row["path"].casefold() for row in held_rows}) == 109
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

custody = {"native_calls": 0, "read_requests": 0, "live_handles": 0, "peak_handles": 0,
           "acquired": False, "copies": [], "first": [], "final": [], "closes": []}

def custody_retain(reason):
    record = {"state": "UNKNOWN_RETAINED", "reason": reason, "custody": custody,
              "guard_state": globals().get("result", {})}
    path = HERE / "custody.unknown.json"
    if not path.exists():
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(record, stream, ensure_ascii=True, indent=2)
            stream.write("\n"); stream.flush(); os.fsync(stream.fileno())
    print("UNKNOWN_SOURCE_CUSTODY_RETAINED:" + reason, flush=True)
    while True: time.sleep(30)

def custody_charge(request=0, cleanup=False):
    limit = 1500 if cleanup else 1200
    if custody["native_calls"] + 1 > limit or custody["read_requests"] + request > 32768:
        custody_retain("BUDGET")
    custody["native_calls"] += 1
    custody["read_requests"] += request

def custody_metadata(handle, reference):
    ident, standard, tag = FileIdInfo(), FileStandardInfo(), FileTagInfo()
    for kind, item in ((18, ident), (1, standard), (9, tag)):
        custody_charge(ctypes.sizeof(item))
        if not k.GetFileInformationByHandleEx(handle, kind, ctypes.byref(item), ctypes.sizeof(item)):
            custody_retain("METADATA_" + str(kind))
    value = {"identity": f"{ident.volume:016x}" + bytes(ident.file_id).hex(),
             "bytes": standard.length, "links": standard.links, "attributes": tag.attributes}
    if (value["identity"] != reference["identity"] or value["bytes"] != reference["bytes"]
            or standard.links < 1 or standard.delete_pending or standard.directory or tag.attributes & 0x400):
        custody_retain("SOURCE_OBJECT_MISMATCH")
    return value

def custody_acquire(process, values):
    if len(values) != 109 or len(set(values)) != 109 or any(type(value) is not int or not 0 < value < (1 << 64) - 1 for value in values):
        custody_retain("SOURCE_HANDLE_LIST")
    for index, (raw, reference) in enumerate(zip(values, held_rows)):
        target = wintypes.HANDLE()
        custody_charge()
        if not k.DuplicateHandle(int(process), raw, k.GetCurrentProcess(), ctypes.byref(target), 0, False, 2) or not target.value:
            custody_retain("DUPLICATE_OUTPUT_" + str(index))
        custody["copies"].append({"index": index, "handle": int(target.value)})
        custody["live_handles"] += 1
        custody["peak_handles"] = max(custody["peak_handles"], custody["live_handles"])
        custody["first"].append({"index": index, "path": reference["path"], **custody_metadata(target, reference)})
    custody["acquired"] = True

def custody_finish():
    if not custody["copies"]:
        result["source_custody"] = {"state": "NOT_ACQUIRED", **custody}
        return
    final = result.get("guard_final", {})
    terminals = result.get("custody_native_role_terminals", [])
    if not (result.get("guard_same_original_identity") and result.get("guard_both_streams_eof")
            and result.get("guard_original_handle_closed") and final.get("closed") == 109
            and final.get("role_process_starts") == final.get("role_results") == len(terminals)
            and all(item.get("stdout_eof") and item.get("stderr_eof")
                    and int(item.get("exited", "0")) > int(item.get("created", "0")) > 0 for item in terminals)):
        custody_retain("CHILD_TERMINALS_UNCONFIRMED")
    for item in custody["copies"]:
        index = item["index"]
        found = custody_metadata(item["handle"], held_rows[index])
        if found != {key: custody["first"][index][key] for key in ("identity", "bytes", "links", "attributes")}:
            custody_retain("FINAL_SOURCE_CHANGE_" + str(index))
        custody["final"].append({"index": index, "path": held_rows[index]["path"], **found})
    before = {"schema": "r56-custody109-before-release/1", "state": "TERMINALS_AND_METADATA_CONFIRMED",
              "guard_terminal": result.get("guard_terminal"), "roles": terminals,
              "first": custody["first"], "final": custody["final"],
              "native_calls_before_close": custody["native_calls"], "read_requests": custody["read_requests"]}
    body = (json.dumps(before, ensure_ascii=True, indent=2) + "\n").encode()
    custody["before_release_record"] = save_raw("custody.before_release.json", body)
    while custody["copies"]:
        item = custody["copies"][-1]
        custody_charge(cleanup=True)
        if not k.CloseHandle(item["handle"]):
            custody["closes"].append({"index": item["index"], "returned": False, "error": ctypes.get_last_error()})
            custody_retain("SOURCE_CLOSE_" + str(item["index"]))
        custody["closes"].append({"index": item["index"], "returned": True})
        custody["copies"].pop(); custody["live_handles"] -= 1
    result["source_custody"] = {"state": "SOURCE_DUPLICATES_RELEASED_AFTER_KNOWN_ROLE_TERMINALS", **custody}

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

result = {"schema": "r56-v20-custody109-live-diagnostic/1", "state": "UNKNOWN", "guard_starts": 0,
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
release_authorized = False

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
    source_handles = ready_object.get("source_handles", [])
    ready = (ready_object.get("phase") == "GUARDS_HELD" and ready_object.get("verified") == 109
             and type(sections) is list and len(sections) == 20 and len(set(sections)) == 20
             and all(type(value) is int and 0 < value < (1 << 64) - 1 for value in sections)
             and guard.poll() is None)
    result["guard_ready"] = ready_object
    if not ready:
        raise RuntimeError("GUARD_READY_UNKNOWN")
    event("GUARDS_HELD", verified=109, sections=20)
    custody_acquire(guard_handle, source_handles)
    event("SOURCE_CUSTODY_ACQUIRED", count=custody["live_handles"])
    event("ORDINARY_PEER_REQUIRED", pid=guard.pid, created=guard_initial.get("created"))
    marker_path = HERE / "ordinary_peer.actual.json"
    deadline = time.monotonic() + 20
    while not marker_path.exists():
        if guard.poll() is not None: raise RuntimeError("GUARD_EXITED_BEFORE_PEER")
        if time.monotonic() >= deadline: raise RuntimeError("ORDINARY_PEER_TIMEOUT")
        time.sleep(0.05)
    marker_raw = marker_path.read_bytes()
    if len(marker_raw) > 8192: raise RuntimeError("ORDINARY_PEER_RECORD_TOO_LARGE")
    marker = json.loads(marker_raw)
    if not (marker.get("state") == "PASS_SCOPED_ACCESS" and marker.get("pid") == guard.pid
            and marker.get("created") == guard_initial.get("created")):
        raise RuntimeError("ORDINARY_PEER_BINDING_UNCONFIRMED")
    result["ordinary_peer_sha256"] = hashlib.sha256(marker_raw).hexdigest()
    release_authorized = True
    event("NATIVE_ROLE_CONTROL_READY")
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
                remaining, err = guard.communicate(b"G" if release_authorized else b"X", timeout=35)
            else:
                remaining, err = guard.communicate(timeout=35)
            result["guard_stdout"] = save_raw("guard.stdout.raw", remaining)
            result["guard_stderr"] = save_raw("guard.stderr.raw", err)
            result["guard_terminal"] = snapshot(guard)
            result["guard_exit"] = guard.returncode
            result["guard_both_streams_eof"] = True
            result["guard_same_original_identity"] = same(guard, guard_handle, guard_initial, result["guard_terminal"], GUARD)
            messages = [json.loads(line) for line in remaining.splitlines()]
            if result.get("guard_ready", {}).get("schema") == "r56-native-source-guard-fixture/1": messages.insert(0, result["guard_ready"])
            native_roles = [m for m in messages if m.get("phase") == "ROLE_RESULT"]
            result["custody_native_role_terminals"] = [{key: value for key, value in item.items() if key not in ("stdout_b64", "stderr_b64")} for item in native_roles]
            native_final = [m for m in messages if m.get("schema") == "r56-native-source-guard-fixture/1"]
            ordered_receipts = [m for m in messages if m.get("phase") in ("RECEIPT_WRITER_TERMINAL", "RECEIPT_SENT")]
            if len(ordered_receipts) not in (0, 8): raise RuntimeError("WRITER_TERMINAL_RECORD_COUNT")
            if not native_roles and ordered_receipts: raise RuntimeError("UNEXPECTED_RECEIPTS_WITHOUT_ROLES")
            for i in range(0, len(ordered_receipts), 2):
                first, second = ordered_receipts[i:i+2]
                if first.get("phase") != "RECEIPT_WRITER_TERMINAL" or second.get("phase") != "RECEIPT_SENT" or first.get("bytes") != second.get("bytes"):
                    raise RuntimeError("WRITER_TERMINAL_SEQUENCE")
            result["receipt_writer_records"] = ordered_receipts
            receipt_sent = {m.get("role"): m for m in messages if m.get("phase") == "RECEIPT_SENT"}
            if native_roles and set(receipt_sent) != {"ROOT", "H", "L", "W"}: raise RuntimeError("GUARD_RECEIPT_COUNT_UNKNOWN")
            if len(native_final) != 1 or len(native_roles) > 4:
                raise RuntimeError("NATIVE_ROLE_REPORT_SHAPE")
            result["guard_final"] = native_final[0]
            expected_images = None
            for entry in native_roles:
                role = entry.get("role")
                if role not in ("ROOT", "H", "L", "W") or role in result["roles"]:
                    raise RuntimeError("NATIVE_ROLE_IDENTITY")
                expected_images = {item["path"].casefold(): item for item in held_rows[:20 if role == "W" else 18]}
                stdout = base64.b64decode(entry["stdout_b64"], validate=True)
                stderr = base64.b64decode(entry["stderr_b64"], validate=True)
                row = {"native": {key: value for key, value in entry.items() if key not in ("stdout_b64", "stderr_b64")},
                       "stdout": save_raw(role + ".stdout.raw", stdout), "stderr": save_raw(role + ".stderr.raw", stderr)}
                result["roles"][role] = row
                if not (entry.get("state") == "PASS" and entry.get("exit") == 0 and entry.get("stdout_eof") is True
                        and entry.get("stderr_eof") is True and int(entry.get("created", "0")) > 0
                        and int(entry.get("exited", "0")) > int(entry.get("created", "0")) and not stderr):
                    raise RuntimeError("NATIVE_ROLE_TERMINAL_UNKNOWN:" + role)
                items = [json.loads(line) for line in stdout.splitlines()]
                receipt_lines = [item for item in items if item.get("phase") == "NONFORMAL_RECEIPT"]
                if len(receipt_lines) != 1: raise RuntimeError("RECEIPT_RAW_RECORD_UNKNOWN")
                receipt_line = receipt_lines[0]
                if receipt_line.get("birth_verified_before_workload") is not True: raise RuntimeError("RECEIPT_BIRTH_NOT_VERIFIED")
                receipt_raw = bytes.fromhex(receipt_line["raw_hex"])
                expected_records = EXPECTED_RECEIPT_RECORDS
                expected_frame = {"schema": "r56-nonformal-guard-receipt/1", "role": role, "pid": entry["pid"],
                                  "created": entry["created"], "plan_sha256": EXPECTED_PLAN_SHA,
                                  "records": [dict(sorted(item.items())) for item in expected_records]}
                expected_raw = json.dumps(expected_frame, ensure_ascii=True, separators=(",", ":")).encode("ascii")
                if not (receipt_raw == expected_raw and len(receipt_raw) == receipt_sent[role]["bytes"]
                        and hashlib.sha256(receipt_raw).hexdigest() == receipt_line["raw_sha256"]):
                    raise RuntimeError("RECEIPT_RAW_MISMATCH")
                row["receipt_raw"] = save_raw(role + ".receipt.raw", receipt_raw)
                mapped = [item["row"] for item in items if item.get("phase") == "MAPPING_ROW"]
                finals = [item["result"] for item in items if item.get("phase") == "FINAL"]
                if len(mapped) != (20 if role == "W" else 18) or len(finals) != 1:
                    raise RuntimeError("NATIVE_ROLE_MAPPING_SHAPE:" + role)
                worker, coverage = finals[0], finals[0].get("module_source_coverage", {})
                received = worker.get("nonformal_receipt", {})
                sent = receipt_sent[role]
                if not (sent.get("pid") == entry.get("pid") == received.get("pid") and sent.get("created") == entry.get("created") == received.get("created") and sent.get("bytes") == received.get("bytes") and received.get("records_sha256") == "6229e93c5b0da613b1d5072c4de30cc20ec4681f4b793531ca403023a923afd9" and received.get("formal_authority") is False and received.get("birth_verified_before_workload") is True
                        and received.get("identity_calls") == 2 and received.get("identity_buffer_bytes") == 32):
                    raise RuntimeError("NONFORMAL_RECEIPT_BINDING_UNKNOWN:" + role)
                row["nonformal_guard_receipt"] = {"sent": sent, "received": received}
                probe = worker.get("probe", {})
                if not ({item.get("path", "").casefold() for item in mapped} == set(expected_images)
                        and all(item.get("identity") == expected_images[item["path"].casefold()]["identity"]
                                and item.get("same_ntstatus") == 0 and item.get("section_access") == 4
                                and item.get("inheritance_cleared") is True and item.get("view_unmapped") is True
                                and item.get("section_closed") is True for item in mapped)
                        and worker.get("mapping", {}).get("negative_ntstatus") == 0xC00000D4
                        and probe.get("role") == role and probe.get("loader_default_closed") is True
                        and probe.get("formal_admission_called") is False and probe.get("driver_main_called") is (role == "W")
                        and probe.get("driver_guard_hits") == (1 if role == "W" else 0)
                        and worker.get("ctypes_loaded") is False and coverage.get("source_path_count") == 109
                        and coverage.get("unheld_origins") == [] and coverage.get("relative_origins") == []
                        and coverage.get("existing_caches") == []):
                    raise RuntimeError("NATIVE_ROLE_MAPPING_UNKNOWN:" + role)
                if role == "W":
                    late = [item for item in mapped if item.get("timing") == "POST_WORKLOAD"]
                    if len(late) != 2 or {item["path"].casefold() for item in late} != {item["path"].casefold() for item in held_rows[18:20]}:
                        raise RuntimeError("POST_WORKLOAD_IMAGE_BINDING_UNKNOWN")
                    workload = worker.get("workload")
                    if not (type(workload) is dict and workload.get("state") == "PASS_LOCAL_BATCH"
                            and workload.get("completed") == 17 and len(workload.get("variants", [])) == 17
                            and workload.get("excluded") == ["R52-MF-T01/BASE", "R52-MF-T13/BASE", "R52-MF-T14/BASE"]
                            and workload.get("original28_and54") == "NOT_RUN"
                            and workload.get("budget", {}).get("callbacks") == 34
                            and workload.get("budget", {}).get("faults") == 33
                            and type(workload.get("witness_bytes")) is int and 0 < workload["witness_bytes"] <= 262144
                            and type(workload.get("witness_sha256")) is str and len(workload["witness_sha256"]) == 64):
                        raise RuntimeError("BATCH_LOCAL_WORKLOAD_UNKNOWN")
                row.update(mapped_rows=mapped, worker=worker)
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
    custody_finish()
    result["self_pin_cost"] = pin_cost
    final = result.get("guard_final", {})
    if (not result["issues"] and len(result["roles"]) == 4 and result.get("guard_exit") == 0
            and result.get("guard_same_original_identity") and result.get("guard_both_streams_eof")
            and result.get("guard_original_handle_closed") and final.get("state") == "PASS_SCOPED"
            and final.get("security_first") == final.get("security_final") == final.get("closed") == 109
            and final.get("sections_opened") == final.get("sections_closed") == 20
            and final.get("self_same") == 0 and final.get("self_negative") == 0xC00000D4
            and final.get("self_section_closed") == 1 and final.get("token_stage") == "READY" and final.get("linked_validated") == final.get("linked_closed") == 1 and result.get("self_duplicate_close_returned")
            and result.get("guard_source_section_closed") and result.get("guard_source_file_closed")
            and final.get("role_process_starts") == final.get("role_results") == 4
            and result["duplicate_calls"] == result["duplicate_closes"] == 0
            and result.get("source_custody", {}).get("live_handles") == 0
            and len(result.get("source_custody", {}).get("closes", [])) == 109):
        result["state"] = "PASS_SCOPED_NATIVE_BATCH_FIXTURE"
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
