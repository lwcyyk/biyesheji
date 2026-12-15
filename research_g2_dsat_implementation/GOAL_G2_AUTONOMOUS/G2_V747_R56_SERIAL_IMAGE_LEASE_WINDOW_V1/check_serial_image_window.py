"""Stream one source lease per role over two ordinary fixture pipes."""

import _winapi as win
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V739 = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1"
V740 = ROOT / "G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1"
ROLES = ("ROOT", "H", "L", "W")
CAP = 65536


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(path, sha):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == sha, "SERIAL_INPUT_PIN")
    return raw


def child_script(prior):
    body = prior["PREFIX"]
    signature = "role, loader_path, size, digest = sys.argv[1:]"
    marker = "payload = {'phase':'PREFIX_READY'"
    need(body.count(signature) == body.count(marker) == 1, "SERIAL_PREFIX_LAYOUT")
    body = body.replace(signature, "role, loader_path, size, digest = sys.argv[1:5]")
    verifier = (HERE / "serial_image_consumer.py").read_text(encoding="utf-8")
    attached = r"""
offer_pipe, ack_pipe = map(int, sys.argv[5:7])
records = target.json.loads(sys.argv[7])
io = globals_for_loader['_winapi']
sent, received = 0, 0

def signal(code, ordinal):
    global sent
    packet = code + ordinal.to_bytes(4, 'little')
    if io.WriteFile(ack_pipe, packet) != (len(packet), 0):
        raise RuntimeError('SERIAL_ACK_SHORT')
    sent += len(packet)

def next_source(ordinal, row):
    global received
    signal(b'N', ordinal)
    block = bytearray()
    while len(block) < 12:
        amount = 12-len(block)
        piece, status = io.ReadFile(offer_pipe, amount)
        received += amount
        if status != 0 or not piece:
            raise RuntimeError('SERIAL_OFFER_SHORT')
        block.extend(piece)
    if int.from_bytes(block[:4], 'little') != ordinal:
        raise RuntimeError('SERIAL_OFFER_ORDINAL')
    return int.from_bytes(block[4:], 'little')

def closed_source(ordinal, row):
    signal(b'C', ordinal)

try:
    serial = verify_serial_images(target._DIRECT_COMPONENTS['backend'], target.os.path, records,
                                  next_source, closed_source)
finally:
    io.CloseHandle(offer_pipe)
    io.CloseHandle(ack_pipe)
serial.update(wire_reads=received, wire_writes=sent, independent_readers_closed=True)
"""
    body = body.replace(marker, verifier + "\n" + attached + marker)
    return body.replace("'named_loader_charge':charge", "'serial':serial, 'named_loader_charge':charge", 1)


def parent_read(peek, lane, count, state):
    end = time.monotonic() + 8
    out = bytearray()
    while len(out) < count:
        need(time.monotonic() < end, "SERIAL_ACK_TIMEOUT")
        available = wintypes.DWORD()
        need(peek(lane, None, 0, None, ctypes.byref(available), None), "SERIAL_ACK_PEEK")
        state["peeks"] += 1
        if not available.value:
            time.sleep(0.002)
            continue
        width = min(count-len(out), available.value)
        data, status = win.ReadFile(lane, width)
        state["reads"] += width
        need(status == 0 and len(data) == width, "SERIAL_ACK_SHORT")
        out.extend(data)
    return bytes(out)


def role_window(backend, role, script, records, originals):
    k32 = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
    peek = k32.PeekNamedPipe
    peek.argtypes = (wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)
    peek.restype = wintypes.BOOL
    holder = win.GetCurrentProcess()
    with ExitStack() as controller, ExitStack() as launch:
        offer_r, offer_w = win.CreatePipe(None, 4096)
        ack_r, ack_w = win.CreatePipe(None, 4096)
        controller.callback(win.CloseHandle, offer_w)
        controller.callback(win.CloseHandle, ack_r)
        launch.callback(win.CloseHandle, offer_r)
        launch.callback(win.CloseHandle, ack_w)
        role_in = win.DuplicateHandle(holder, offer_r, holder, 0x120089, True, 0)
        launch.callback(win.CloseHandle, role_in)
        role_out = win.DuplicateHandle(holder, ack_w, holder, 0x120116, True, 0)
        launch.callback(win.CloseHandle, role_out)
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list":[role_in, role_out]})
        interpreter = backend["PYTHON"]
        args = [str(interpreter), "-I", "-S", "-B", "-u", "-X", "utf8", "-c", script, role,
                str(backend["LOADER"]), str(backend["LOADER_BYTES"]), backend["LOADER_SHA"], str(role_in), str(role_out),
                json.dumps(records, ensure_ascii=True, separators=(",", ":"))]
        proc = subprocess.Popen(args, startupinfo=startup, close_fds=True, creationflags=8,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(interpreter.parent))
        launch.close()
        original = int(proc._handle)
        before = backend["birth"](original)
        need(before["exited"] == "0" and before["pid"] == proc.pid, "SERIAL_FIXTURE_PROCESS_ORIGINAL")
        meter = {"reads":0,"writes":0,"peeks":0}
        released = 0
        issues = []
        with ThreadPoolExecutor(max_workers=2) as capture:
            raw_out = capture.submit(backend["peek_read"], proc.stdout)
            raw_err = capture.submit(backend["peek_read"], proc.stderr)
            try:
                for ordinal,row in enumerate(records,1):
                    order = ordinal.to_bytes(4, "little")
                    need(parent_read(peek, ack_r, 5, meter) == b"N"+order, "SERIAL_REQUEST_ORDER")
                    need(backend["birth"](original) == before and backend["wait"](original,0) == 258, "SERIAL_REAL_RECIPIENT")
                    remote = win.DuplicateHandle(holder, originals[row["identity"]], original, 0x120089, False, 0)
                    grant = order + remote.to_bytes(8, "little")
                    need(win.WriteFile(offer_w, grant) == (len(grant),0), "SERIAL_OFFER_WRITE")
                    meter["writes"] += len(grant)
                    need(parent_read(peek, ack_r, 5, meter) == b"C"+order, "SERIAL_RELEASE_ORDER")
                    # The receiver is waiting for the next offer; the prior handle number must be gone.
                    try:
                        late = win.DuplicateHandle(original, remote, holder, 0x80, False, 0)
                    except OSError as error:
                        need(error.winerror == 6, "SERIAL_LEASE_RELEASE_UNKNOWN")
                    else:
                        win.CloseHandle(late)
                        raise ValueError("SERIAL_PRIOR_LEASE_STILL_PRESENT")
                    released += 1
                need(proc.stdin.write(b"X") == 1, "SERIAL_FIXTURE_RELEASE")
            except Exception as error:
                issues.append(type(error).__name__+":"+str(error)[:256])
            finally:
                proc.stdin.close()
                controller.close()
            proc.wait(timeout=9)
            out, err = raw_out.result(timeout=2), raw_err.result(timeout=2)
        after = backend["birth"](original)
        need(after["pid"] == before["pid"] and after["created"] == before["created"]
             and int(after["exited"]) > int(after["created"]) and backend["wait"](original, 0) == 0,
             "SERIAL_FIXTURE_TERMINAL")
        proc.stdout.close()
        proc.stderr.close()
        proc._handle.Close()
    result = {"role":role,"birth":before,"terminal":after,"exit_code":proc.returncode,
              "original_closed":True,"stdout_EOF":True,"stderr_EOF":True,"stdout_b64":base64.b64encode(out).decode("ascii"),
              "stderr_b64":base64.b64encode(err).decode("ascii"),"confirmed_released_leases":released,
              "issuer_transport":meter,"issues":issues}
    if not issues and proc.returncode == 0 and not err:
        receipt=json.loads(out)
        need(not receipt["formal_loader_enabled"] and receipt["role"] == role,"SERIAL_RECEIVER_SCOPE")
        result["serial"] = receipt["serial"]
        need(result["serial"]["all_leases_closed"] and result["serial"]["acquired_leases"] == released == len(records)
             and result["serial"]["local_mapped_source_handle_peak"] == 2,"SERIAL_MEASURED_WINDOW")
        result["state"] = "PASS_SERIAL_ROLE_PREFIX_ONLY"
    else:
        result["state"] = "UNKNOWN_NO_RETRY"
    return result


def main():
    pinned(V739/"observe_role_prefix.py", "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba")
    pinned(V740/"check_shared_image_custody.py", "a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c")
    prior = runpy.run_path(str(V739/"observe_role_prefix.py"))
    prior_holder = runpy.run_path(str(V740/"check_shared_image_custody.py"))
    v740 = json.loads(pinned(V740/"shared_image_custody.actual.json", "2b424c47b4b533ac543c0f9a635bd4ee0f08209207ef150d3c5f5f33d5a7f659"))
    records = [{k:row[k] for k in ("path", "identity", "bytes", "sha256")} for row in v740["holders"]]
    records.sort(key=lambda x: x["path"].casefold())
    need(len(records)==17,"SERIAL_FIXED_SOURCE_SCOPE")
    path=HERE/"serial_image_window.actual.json"
    need(not path.exists(), "SERIAL_FIXTURE_ALREADY_RECORDED")
    with (HERE/"fixture.intent.json").open("x", encoding="utf-8") as out:
        json.dump({"scope":"ordinary serial same-backing fixture","formal_R56_starts":0,"automatic_retries":0},out)
    children, original_meter, sources = [], 0, {}
    script = child_script(prior)
    with ExitStack() as originals:
        for spec in records:
            fd, raw = prior_holder["original_source"](originals, spec["path"])
            checked,meter = prior_holder["check_body"](fd, raw, spec)
            sources[spec["identity"]] = raw
            original_meter += meter["body_and_EOF_requested"]
        for role in ROLES:
            children.append(role_window(prior, role, script, records, sources))
        need(all(prior_holder["file_id"](sources[x["identity"]]) == x["identity"] for x in records), "SERIAL_HOLDER_TERMINAL_ID")
    passed = all(row["state"] == "PASS_SERIAL_ROLE_PREFIX_ONLY" for row in children)
    result = {"state":"PASS_SERIAL_ONE_SOURCE_TWO_HANDLE_WINDOW_ONLY" if passed else "UNKNOWN_NO_RETRY",
              "holder_body_and_EOF_requested":original_meter,"holder_sources_closed":True,"roles":children,
              "ordinary_fixture_starts":len(children),"formal_R56_starts":0,"protected_writes":0,"automatic_retries":0}
    with path.open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(json.dumps({"state":result["state"],"roles":{x["role"]:x["state"] for x in children}}))
    if not passed:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
