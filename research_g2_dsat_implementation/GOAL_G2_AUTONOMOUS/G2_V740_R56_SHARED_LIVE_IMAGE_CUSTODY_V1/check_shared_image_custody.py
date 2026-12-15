"""One live holder, four V619 setup prefixes, and a distinct equal-byte control."""

import _winapi as win
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import runpy
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
BASIS = HERE.parent / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1"
ROLES = ("ROOT", "H", "L", "W")
BLOCK = 65536
CAP = 65536


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def norm(path):
    return os.path.normcase(os.path.normpath(path))


def load(path, digest=None):
    raw = path.read_bytes()
    require(digest is None or digest == sha256(raw).hexdigest(), "SHARED_INPUT_PIN")
    return json.loads(raw)


def save(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")


def child_prefix(old):
    marker = "payload = {'phase':'PREFIX_READY'"
    require(old.count(marker) == 1, "SHARED_PREFIX_MARKER")
    consumer = (HERE / "held_image_consumer.py").read_text(encoding="utf-8")
    setup = r"""
control = sys.stdin.buffer.readline(16385)
if len(control) > 16384 or not control.endswith(b'\n'):
    raise RuntimeError('SHARED_PREFIX_CONTROL_WIDTH')
request = target.json.loads(control)
image_receipt = observe_shared_images(target._DIRECT_COMPONENTS['backend'], target.os.path,
                                      request['rows'], request.get('alternate'))
image_receipt['source_copy_close_pending'] = True
"""
    shutdown = r"""
for supplied in request['rows'] + ([request['alternate']] if request.get('alternate') else []):
    globals_for_loader['_winapi'].CloseHandle(supplied['handle'])
ack = target.json.dumps({'phase':'SOURCE_COPIES_CLOSED','roles':role,'count':len(request['rows'])+
                        int(request.get('alternate') is not None)},
                        ensure_ascii=True,separators=(',',':')).encode('ascii') + b'\n'
if sys.stdout.buffer.write(ack) != len(ack):
    raise RuntimeError('SHARED_CLOSE_ACK')
sys.stdout.buffer.flush()
"""
    changed = old.replace(marker, consumer + "\n" + setup + marker)
    return changed.replace("'named_loader_charge':charge", "'shared_live_images':image_receipt, 'named_loader_charge':charge", 1) + shutdown


def file_id(handle):
    kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
    info = kernel.GetFileInformationByHandleEx
    info.argtypes = (ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint)
    info.restype = ctypes.c_int
    out = ctypes.create_string_buffer(24)
    if not info(handle, 18, out, len(out)):
        raise ctypes.WinError(ctypes.get_last_error(), "holder file identity")
    return f"{int.from_bytes(out.raw[:8], 'little'):016x}" + out.raw[8:].hex()


def original_source(stack, path):
    raw = win.CreateFile(str(path), 0x80000000, 1, 0, 3, 0x00200000, 0)
    try:
        fd = msvcrt.open_osfhandle(raw, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        win.CloseHandle(raw)
        raise
    stack.callback(os.close, fd)
    return fd, raw


def check_body(fd, raw, expected=None, copy=None):
    first = os.fstat(fd)
    identity = file_id(raw)
    left = first.st_size
    hasher = sha256()
    requests = count = 0
    while left:
        width = min(left, BLOCK)
        data = os.read(fd, width)
        require(len(data) == width, "SHARED_HOLDER_SHORT_BODY")
        if copy is not None:
            require(copy.write(data) == width, "SHARED_CONTROL_COPY_SHORT")
        left -= width
        requests += width
        count += 1
        hasher.update(data)
    require(os.read(fd, 1) == b"", "SHARED_HOLDER_EOF")
    last = os.fstat(fd)
    require(first.st_size == last.st_size and first.st_mtime_ns == last.st_mtime_ns and identity == file_id(raw),
            "SHARED_HOLDER_ORIGINAL_CHANGED")
    result = {"identity": identity, "bytes": first.st_size, "sha256": hasher.hexdigest()}
    if expected is not None:
        require(result == {key: expected[key] for key in result}, "SHARED_HOLDER_LOCKED_SOURCE_MISMATCH")
    return result, {"body_and_EOF_requested": requests + 1, "reads": count + 1}


def run_role(prior, role, script, paths, raw_handles, alternate):
    owner = win.GetCurrentProcess()
    launch_rows = []
    negative = None
    with ExitStack() as temporary_copies:
        for source in paths + ([] if alternate is None else [alternate]):
            local = raw_handles[source["identity"]]
            copy = win.DuplicateHandle(owner, local, owner, 0x120089, True, 0)
            temporary_copies.callback(win.CloseHandle, copy)
            row = {**source, "handle": copy}
            if source is alternate:
                negative = row
            else:
                launch_rows.append(row)
        handles = [row["handle"] for row in launch_rows] + ([] if negative is None else [negative["handle"]])
        require(len(handles) == len(set(handles)), "SHARED_LAUNCH_HANDLE_ALIAS")
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": handles})
        python = prior["PYTHON"]
        argv = [str(python), "-I", "-S", "-B", "-u", "-X", "utf8", "-c", script, role,
                str(prior["LOADER"]), str(prior["LOADER_BYTES"]), prior["LOADER_SHA"]]
        p = subprocess.Popen(argv, startupinfo=startup, close_fds=True, creationflags=8, cwd=str(python.parent),
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    original = int(p._handle)
    birth = prior["birth"]
    first = birth(original)
    require(first["pid"] == p.pid and first["exited"] == "0", "SHARED_FIXTURE_ORIGINAL_BIRTH")
    request = json.dumps({"rows": launch_rows, "alternate": negative}, separators=(",", ":"), ensure_ascii=True).encode("ascii") + b"\n"
    require(len(request) <= 16384, "SHARED_FIXTURE_CONTROL_WIDTH")
    first_line = b""
    result = {"role": role, "state": "UNKNOWN_NO_RETRY", "birth": first,
              "prelaunch_copies_closed": True, "control_write_bytes": len(request)}
    with ThreadPoolExecutor(max_workers=2) as threads:
        ready = threads.submit(p.stdout.readline, CAP + 1)
        errors = threads.submit(prior["peek_read"], p.stderr)
        try:
            require(p.stdin.write(request) == len(request), "SHARED_FIXTURE_CONTROL_SHORT")
            p.stdin.flush()
            first_line = ready.result(timeout=10)
            require(0 < len(first_line) <= CAP and first_line.endswith(b"\n"), "SHARED_FIXTURE_READY_WIDTH")
            returned = json.loads(first_line)
            require(returned["phase"] == "PREFIX_READY" and returned["role"] == role
                    and returned["formal_loader_enabled"] is False, "SHARED_FIXTURE_READY_SCOPE")
            require(birth(original) == first and prior["wait"](original, 0) == 258, "SHARED_FIXTURE_LIVE")
            shared = returned["shared_live_images"]
            require(len(shared["matched"]) == len(paths)
                    and all(row["status"] == 0 for row in shared["matched"]), "SHARED_FIXTURE_POSITIVE_MAPPINGS")
            require((shared["negative_equal_bytes"] is None) is (alternate is None), "SHARED_FIXTURE_NEGATIVE_SCOPE")
            result["mapping_receipt"] = shared
            require(p.stdin.write(b"X") == 1, "SHARED_FIXTURE_RELEASE_SHORT")
        except Exception as error:
            result["issue"] = type(error).__name__ + ":" + str(error)[:255]
        finally:
            p.stdin.close()
        p.wait(timeout=10)
        if not first_line:
            first_line = ready.result(timeout=2)
        tail = prior["peek_read"](p.stdout)
        stderr = errors.result(timeout=2)
    closed = None
    if "issue" not in result and p.returncode == 0:
        closed = json.loads(tail)
        require(closed == {"phase": "SOURCE_COPIES_CLOSED", "roles": role, "count": len(handles)},
                "SHARED_FIXTURE_CLOSE_ACK")
    terminal = birth(original)
    require(terminal["created"] == first["created"] and terminal["pid"] == first["pid"]
            and prior["wait"](original, 0) == 0, "SHARED_FIXTURE_TRUE_TERMINAL")
    p.stdout.close()
    p.stderr.close()
    p._handle.Close()
    result.update(terminal=terminal, exit_code=p.returncode, original_close_returned=True,
                  stdout_EOF=True, stderr_EOF=True, child_source_copies_closed=closed,
                  stdout_base64=base64.b64encode(first_line + tail).decode("ascii"),
                  stderr_base64=base64.b64encode(stderr).decode("ascii"))
    if closed and not stderr:
        result["state"] = "PASS_SHARED_PREFIX_IMAGES_ONLY"
    return result


def main():
    prefix_observer = BASIS / "observe_role_prefix.py"
    require(sha256(prefix_observer.read_bytes()).hexdigest() == "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba", "SHARED_OBSERVER_PIN")
    prior = runpy.run_path(str(prefix_observer))
    python, loader = prior["PYTHON"], prior["LOADER"]
    require(sha256(python.read_bytes()).hexdigest() == prior["PYTHON_SHA"]
            and sha256(loader.read_bytes()).hexdigest() == prior["LOADER_SHA"], "SHARED_FIXTURE_INTERPRETER_AND_LOADER")
    record = load(BASIS / "role_prefixes.actual.json", "09802bfb534062cf7b808ab41f3789e1986ceb071c966f359e9d2dfe9f9bc424")
    catalogue = load(BASIS / "census_read_floor.actual.json", "c3a90f3fbafc33efda6f01000ae02f43d0033aedacfedb12eeda31e21ee785bf")
    require(record["state"] == "PASS_CURRENT_V619_PREFIX_CENSUS_ONLY", "SHARED_PRIOR_PREFIXES")
    observed = [{norm(path) for path in row["images"]} for row in record["rows"]]
    require(len(observed) == 4 and all(keys == observed[0] for keys in observed) and len(observed[0]) == 17,
            "SHARED_EXPECTED_ROLE_IMAGE_SETS")
    result = HERE / "shared_image_custody.actual.json"
    require(not result.exists(), "SHARED_ALREADY_RECORDED")
    save(HERE / "fixture.intent.json", {"scope": "One ordinary read holder and four prefixes, formal launcher stays closed",
                                        "formal_R56_starts": 0, "protected_writes": 0, "automatic_retries": 0})
    script = child_prefix(prior["PREFIX"])
    started = []
    holders = []
    raw_handles = {}
    retained = []
    with tempfile.TemporaryDirectory(prefix="equal-bytes-control-", dir=HERE) as scratch, ExitStack() as originals:
        alternate_path = Path(scratch) / "equal-bytes.dat"
        python_name = None
        for key in sorted(observed[0]):
            expected = catalogue["sources"][key]
            path = expected["path"]
            fd, raw = original_source(originals, path)
            if Path(path).name.casefold() == "python312.dll":
                python_name = path
                with alternate_path.open("xb", buffering=0) as copy:
                    values, meter = check_body(fd, raw, expected, copy=copy)
                    os.fsync(copy.fileno())
            else:
                values, meter = check_body(fd, raw, expected)
            holders.append({"path": path, **values, "initial_EOF": True, "meter": meter})
            raw_handles[values["identity"]] = raw
            retained.append((fd, raw, values))
        require(python_name is not None and len(raw_handles) == len(holders) == 17, "SHARED_HOLDER_IDENTITY_SET")
        copy_fd, copy_raw = original_source(originals, alternate_path)
        other, control_bill = check_body(copy_fd, copy_raw)
        positive = next(row for row in holders if row["path"] == python_name)
        require(other["identity"] not in raw_handles and other["sha256"] == positive["sha256"]
                and other["bytes"] == positive["bytes"], "SHARED_CONTROL_DIFFERENT_OBJECT_SAME_BYTES")
        raw_handles[other["identity"]] = copy_raw
        offered = [{k: row[k] for k in ("path", "identity", "bytes", "sha256")} for row in holders]
        alternate = {"path": python_name, **other}
        for role in ROLES:
            started.append(run_role(prior, role, script, offered, raw_handles, alternate if role == "W" else None))
        for fd, raw, known in retained:
            require(os.fstat(fd).st_size == known["bytes"] and file_id(raw) == known["identity"], "SHARED_HOLDER_TERMINAL_REBIND")
    measured = sum(row["meter"]["body_and_EOF_requested"] for row in holders)
    normal = all(row["state"] == "PASS_SHARED_PREFIX_IMAGES_ONLY" for row in started)
    value = {"state": "PASS_SHARED_HOLDER_17_MAPPED_IMAGES_FOUR_PREFIXES_ONLY" if normal else "UNKNOWN_NO_RETRY",
             "holders": holders, "roles": started, "holder_terminals_rebound": True, "holder_all_sources_closed": True,
             "holder_body_and_EOF_requested": measured, "negative_copy_control_read_requests": control_bill["body_and_EOF_requested"],
             "negative_copy_control_body_write_bytes": other["bytes"], "formal_R56_starts": 0, "protected_writes": 0,
             "actual_fixture_processes": len(started), "automatic_retries": 0}
    save(result, value)
    print(json.dumps({"state": value["state"], "holder_body_and_EOF_requested": measured,
                      "roles": {row["role"]: row["state"] for row in started}}, ensure_ascii=False))
    if not normal:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
