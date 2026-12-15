"""Join the ordinary object-bound issuer with the pinned same-W workload."""

import _winapi as win
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import importlib.util
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PY312 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
ABI = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V776\g2_platform_abi.cp312-win_amd64.pyd")
CAP = 8192
RECEIPT_CAP = 16384
ATTEMPT = "822".rjust(64, "0")
COUNT = 17
RELEASE = COUNT.to_bytes(4, "little") + b"CLOSE-OK"


def need(value, tag):
    if not value:
        raise RuntimeError(tag)


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


def pin(path, length, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(length + 1)
    need(len(raw) == length and sha256(raw).hexdigest() == digest, "V815_SOURCE:" + path.name)
    return raw


def definitions(path, length, digest):
    scope = {"__name__": "_v815_fixture_definitions", "__file__": str(path)}
    exec(compile(pin(path, length, digest), str(path), "exec", dont_inherit=True), scope)
    return scope


def save(path, raw):
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "V815_SHORT_WRITE")
        stream.flush()
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def emit(value):
    raw = canonical(value) + b"\n"
    need(len(raw) <= RECEIPT_CAP, "V820_STDOUT_RECORD_CAP")
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()


def make_server(helper, name, access=2):
    value = helper["server"](name, access | 0x80000, 8, 1, CAP, CAP, 1000, None)
    need(value and value != ctypes.c_void_p(-1).value, "V815_SERVER")
    return value


def connect(helper, value):
    need(helper["connect"](value, None) or ctypes.get_last_error() == 535, "V815_CONNECT")


def send(handle, payload):
    need(win.WriteFile(handle, payload) == (len(payload), 0), "V815_SEND")


def issue(helper, grant_name, reply_name, request_name):
    frozen = json.loads((HERE / "fixture.dependencies.json").read_bytes())
    specs = frozen["lease_dependencies"]
    lease = {name: definitions(Path(row["path"]), row["bytes"], row["sha256"])
             for name, row in specs.items()}
    api = helper["API"]
    own = win.GetCurrentProcess()
    with ExitStack() as stack:
        sources, source_bytes, identity = lease["source_holder"]["fixture_sources"](stack)
        need(len(sources) == COUNT, "V818_FIXED_SOURCES")
        holder_pin = frozen["T01_holder_helper"]
        holder = definitions(Path(holder_pin["path"]), holder_pin["bytes"], holder_pin["sha256"])
        t01 = []
        for source in frozen["T01_rows"]:
            fd, handle = holder["original_source"](stack, Path(source["path"]))
            checked, meter = holder["check_body"](fd, handle, source)
            t01.append((handle, {**checked, "module": source["module"], "path": source["path"], **meter}))
        need(len(t01) == 6 and len({row["identity"] for _,row in [*sources,*t01]}) == 23,
             "V822_T01_ORIGINALS")
        grant = make_server(helper, grant_name)
        stack.callback(win.CloseHandle, grant)
        reply = make_server(helper, reply_name)
        stack.callback(win.CloseHandle, reply)
        request = make_server(helper, request_name, access=1)
        stack.callback(win.CloseHandle, request)
        rows = [row for _, row in sources]
        emit({"listening": api["live_birth"](own), "source_rows": rows})
        connect(helper, grant)
        connect(helper, reply)
        connect(helper, request)
        packet = json.loads(sys.stdin.buffer.readline(CAP))
        original = packet["recipient_original"]
        expected = packet["grant"]["recipient"]
        deadline = packet["deadline"]
        stack.callback(win.CloseHandle, original)
        need(api["granted_access"](original) == 0x101040 and api["live_birth"](original) == expected,
             "V818_RECIPIENT_ORIGINAL")
        need(0 < deadline - monotonic() <= 8, "V818_SINGLE_DEADLINE")
        costs = {"live": 0, "identity": 0, "duplicate": 0, "retirement_probe": 0, "probe_close": 0,
                 "object_compare": 0, "reply_wire_bytes": 0, "final_wire_bytes": 0}
        retirements = []
        compare = ctypes.WinDLL(r"C:\Windows\System32\KernelBase.dll", use_last_error=True).CompareObjectHandles
        compare.argtypes = (wintypes.HANDLE, wintypes.HANDLE)
        compare.restype = wintypes.BOOL
        reservations = {"PeekNamedPipe": 0, "ReadFile": 0, "FinalReleaseWriteFile": 0}
        caps = {"PeekNamedPipe": 4096, "ReadFile": 170, "FinalReleaseWriteFile": 12}

        def reserve(operation, width):
            candidate = reservations[operation] + width
            if candidate > caps[operation]:
                return False
            reservations[operation] = candidate
            return True

        def same_recipient():
            costs["live"] += 1
            return api["live_birth"](original) == expected

        def same_source(handle, row):
            costs["identity"] += 1
            return identity(handle) == row["identity"]

        def duplicate_readonly(handle):
            costs["duplicate"] += 1
            return win.DuplicateHandle(own, handle, original, 0x120089, False, 0)

        def retired(source, handle):
            need(monotonic() < deadline, "V820_RETIREMENT_DEADLINE")
            event = {"ordinal": len(retirements) + 1, "probe_returned": False,
                     "probe_error": None, "comparison": None, "probe_close_returned": None}
            retirements.append(event)
            costs["retirement_probe"] += 1
            try:
                probe = win.DuplicateHandle(original, handle, own, 0x80, False, 0)
            except OSError as error:
                event["probe_error"] = error.winerror
                if error.winerror == 6:
                    return True
                raise
            event["probe_returned"] = True
            event["probe_close_returned"] = False
            try:
                need(monotonic() < deadline, "V820_OBJECT_COMPARE_DEADLINE")
                costs["object_compare"] += 1
                ctypes.set_last_error(0)
                same = bool(compare(source, probe))
                error = ctypes.get_last_error()
                event["comparison"] = {"same": same, "winerror": error}
            finally:
                costs["probe_close"] += 1
                win.CloseHandle(probe)
                event["probe_close_returned"] = True
            return not same and error == 1656

        def write_reply(body):
            need(monotonic() < deadline and len(body) == 12, "V818_LEASE_REPLY")
            costs["reply_wire_bytes"] += len(body)
            send(reply, body)
            return True

        def peek(until):
            need(monotonic() < until, "V818_ISSUER_PEEK_DEADLINE")
            available, _ = win.PeekNamedPipe(request, 0)
            return available

        def read(width, until):
            need(monotonic() < until, "V818_ISSUER_READ_DEADLINE")
            body, status = win.ReadFile(request, width)
            need(status == 0, "V818_ISSUER_READ")
            return body

        def finish(body, until):
            need(monotonic() < until and body == RELEASE, "V818_ISSUER_RELEASE")
            costs["final_wire_bytes"] += len(body)
            send(reply, body)
            return True

        window = lease["window"]["IssuerSerialWindow"](sources, verify_recipient=same_recipient,
                  verify_source=same_source, duplicate_readonly=duplicate_readonly, confirm_retired=retired,
                  write_reply=write_reply)
        raw = canonical(packet["grant"])
        send(grant, len(raw).to_bytes(4, "little") + raw)
        emit({"grant_bytes": len(raw) + 4, "release_pending": True})
        channel = lease["channel"]["IssuerChannel"](window, deadline=deadline, poll_limit=1024, now=monotonic,
                     pause=sleep, reserve=reserve, peek=peek, read=read, finish=finish).run_once()
        emit({"channel": channel, "lease_costs": costs, "reservations": reservations,
              "retirements": retirements, "source_body_and_EOF_requested": source_bytes})
        need(channel["state"] == "ALL_LEASES_RELEASED_AND_NOTIFIED", "V818_ISSUER_WINDOW_UNKNOWN")
        need(sys.stdin.buffer.read(1) == b"X" and api["wait"](original, 0) == 0,
             "V818_ISSUER_RECIPIENT_TERMINAL_WAIT")
        terminal = api["snapshot"](original)
        need(terminal["pid"] == expected["pid"] and terminal["created"] == expected["created"]
             and int(terminal["exited"]) > 0, "V818_ISSUER_SAME_RECIPIENT_ORIGINAL")
        need(all(identity(h) == row["identity"] for h, row in [*sources,*t01]), "V822_ISSUER_SOURCE_FINAL_IDENTITY")
    emit({"held_through_recipient_terminal": True, "recipient_original": terminal,
          "source_originals_closed": COUNT + len(t01), "T01_holder": [row for _,row in t01]})


def read_line(proc):
    handle = msvcrt.get_osfhandle(proc.stdout.fileno())
    deadline = monotonic() + 8
    data = bytearray()
    while monotonic() < deadline:
        size, _ = win.PeekNamedPipe(handle, 0)
        if not size:
            sleep(.01)
            continue
        chunk, status = win.ReadFile(handle, min(size, CAP + 1 - len(data)))
        need(status == 0 and bool(chunk), "V815_CAPTURE_READ")
        data.extend(chunk)
        need(len(data) <= CAP, "V815_CAPTURE_LIMIT")
        if data.endswith(b"\n"):
            need(data.count(b"\n") == 1, "V815_CAPTURE_LINE_COUNT")
            return bytes(data)
    raise TimeoutError("V815_CAPTURE_DEADLINE")


def terminal(proc, helper, birth, prelude, label, unblock=None):
    out, err = proc.communicate(input=unblock, timeout=8)
    original = helper["API"]["snapshot"](int(proc._handle))
    proc._handle.Close()
    facts = {"birth": birth, "terminal": original, "exit_code": proc.returncode, "original_close_returned": True,
             "stdout_eof": True, "stderr_eof": True,
             "stdout": save(HERE / f"{label}.stdout.raw", prelude + out),
             "stderr": save(HERE / f"{label}.stderr.raw", err)}
    save(HERE / f"{label}.terminal.actual.json", canonical(facts) + b"\n")
    need(proc.returncode == 0 and original["pid"] == birth["pid"] and original["created"] == birth["created"]
         and int(original["exited"]) > 0 and not err and len(out) <= RECEIPT_CAP, "V820_TERMINAL:" + label)
    return facts, out


def preserve_if_open(proc, helper, label, prelude=()):
    if proc._handle.closed:
        return
    try:
        out, err = proc.communicate(timeout=2)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate(timeout=5)
    original = helper["API"]["snapshot"](int(proc._handle))
    proc._handle.Close()
    result = {"state": "UNKNOWN_NO_RETRY", "terminal": original, "exit": proc.returncode,
              "original_close_returned": True, "stdout": save(HERE / f"{label}.failure.stdout.raw", b"".join(prelude) + out),
              "stderr": save(HERE / f"{label}.failure.stderr.raw", err)}
    save(HERE / f"{label}.failure.actual.json", canonical(result) + b"\n")


def parent(helper):
    from uuid import uuid4
    frozen = json.loads((HERE / "fixture.dependencies.json").read_bytes())
    worker = frozen["worker"]
    pin(Path(worker["path"]),worker["bytes"],worker["sha256"])

    pin(PY312, 107312, "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869")
    own = win.GetCurrentProcess()
    parent_birth = helper["API"]["live_birth"](own)
    path = str(Path(__file__).resolve())
    prefix = r"\\.\pipe\g2-v815-" + uuid4().hex
    offer_name, grant_name, reply_name, request_name = (prefix + "-" + part for part in ("offer", "grant", "reply", "request"))
    flags = ["-I", "-S", "-B", "-u", "-X", "utf8"]
    options = {"stdin": subprocess.PIPE, "stdout": subprocess.PIPE, "stderr": subprocess.PIPE, "bufsize": 0,
               "close_fds": True, "creationflags": subprocess.CREATE_NO_WINDOW}
    save(HERE / "fixture.execution.intent.json", canonical({"ordinary_issuer_max": 1, "ordinary_receiver_max": 1,
                                                           "formal_starts": 0, "automatic_retries": 0}) + b"\n")
    with ExitStack() as owner, ExitStack() as copies:
        offer_server = make_server(helper, offer_name)
        owner.callback(win.CloseHandle, offer_server)
        issuer = subprocess.Popen([sys.executable, *flags, path, "--issuer", grant_name, reply_name, request_name], **options)
        issuer_prelude = []
        owner.callback(preserve_if_open, issuer, helper, "issuer", issuer_prelude)
        issuer_birth = helper["API"]["live_birth"](int(issuer._handle))
        first = read_line(issuer)
        issuer_prelude.append(first)
        initial = json.loads(first)
        need(initial["listening"] == issuer_birth and len(initial["source_rows"]) == COUNT,
             "V818_ISSUER_BIRTH_AND_SOURCES")

        def inherit(handle, access):
            result = win.DuplicateHandle(own, handle, own, access, True, 0)
            copies.callback(win.CloseHandle, result)
            return result

        config = {"attempt": ATTEMPT, "parent_birth": parent_birth, "issuer_birth": issuer_birth}
        for tag, name in (("offer_reader", offer_name), ("grant_reader", grant_name), ("reply_reader", reply_name)):
            value = win.CreateFile(name, 0x80000000, 0, 0, 3, 0x00110000, 0)
            copies.callback(win.CloseHandle, value)
            config[tag] = inherit(value, 0x120089)
        request_value = win.CreateFile(request_name, 0x40000000, 0, 0, 3, 0x00110000, 0)
        copies.callback(win.CloseHandle, request_value)
        config["request_writer"] = inherit(request_value, 0x120116)
        connect(helper, offer_server)
        config["deadline"] = monotonic() + 8
        config["parent_original"] = inherit(own, 0x101000)
        config["issuer_original"] = inherit(int(issuer._handle), 0x101000)
        keys = ("offer_reader", "grant_reader", "reply_reader", "request_writer", "parent_original", "issuer_original")
        launch = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [config[key] for key in keys]})
        config["window"] = {key:config[key] for key in ("attempt","offer_reader","grant_reader")}
        config["serial_reply"] = config["reply_reader"]
        config["serial_request"] = config["request_writer"]
        config["source_rows"] = initial["source_rows"]
        config["certificate"] = {"path":str(HERE/"INERT_W_FIXTURE_CERTIFICATE.json"),"bytes":64,"sha256":"7"*64}
        config["loader"] = frozen["loader"]["path"]
        config["loader_bytes"] = frozen["loader"]["bytes"]
        config["loader_sha256"] = frozen["loader"]["sha256"]
        config["overlay"] = frozen["overlay"]
        config["output"] = str(HERE/"outputs")
        config["workload_helper"] = frozen["workload_helper"]["path"]
        config["worker_source_sha256"] = frozen["worker_source"]["sha256"]
        receiver = subprocess.Popen([str(PY312), *flags, worker["path"], canonical(config).decode()],
                                    startupinfo=launch, **options)
        owner.callback(preserve_if_open, receiver, helper, "receiver")
        receiver_birth = helper["API"]["live_birth"](int(receiver._handle))
        copies.close()
        offer = canonical({"schema":"r56-shared-runtime-images/1","role":"W","attempt":ATTEMPT,
                           "certificate":config["certificate"],"holder":issuer_birth,"recipient":receiver_birth,
                           "files":initial["source_rows"]})
        send(offer_server, len(offer).to_bytes(4, "little") + offer)
        grant = {"state": "R56_DESCENDANT_GRANT_BOUND", "role": "W", "attempt": ATTEMPT,
                 "recipient": receiver_birth, "offer_sha256": sha256(offer).hexdigest()}
        broker = win.DuplicateHandle(own, int(receiver._handle), int(issuer._handle), 0x101040, False, 0)
        request = canonical({"grant": grant, "recipient_original": broker, "deadline": config["deadline"]}) + b"\n"
        need(issuer.stdin.write(request) == len(request), "V815_ISSUER_COMMAND")
        second = read_line(issuer)
        issuer_prelude.append(second)
        need(json.loads(second) == {"grant_bytes": len(canonical(grant)) + 4, "release_pending": True},
             "V818_ISSUER_SENT")
        r_end, raw = terminal(receiver, helper, receiver_birth, b"", "receiver", b"X")
        i_end, issuer_tail = terminal(issuer, helper, issuer_birth, first + second, "issuer", b"X")
    receipt = json.loads(raw)
    issuer_window, source_end = [json.loads(line) for line in issuer_tail.splitlines()]
    image = receipt["image_proof"]
    workload = receipt["workload"]
    need(receipt["state"] == "ACCEPTED_FIXTURE" and receipt["original_stdio_preserved"]
         and image["all_leases_closed"] and image["acquired_leases"] == COUNT and len(image["matched"])==COUNT
         and [row["identity"] for row in image["matched"]] == [row["identity"] for row in initial["source_rows"]]
         and receipt["used"]["grant_body_requests"] == len(canonical(grant))+len(offer)+8+12,
         "V822_SAME_W_PROTECTED_IMAGE_AND_FINAL_REPLY")
    need(issuer_window["channel"]["window"]["completed"]==COUNT
         and issuer_window["channel"]["final_release_returned"]
         and source_end["recipient_original"]==r_end["terminal"]
         and source_end["source_originals_closed"]==23, "V822_ISSUER_TERMINAL")
    need(len(workload["variants"])==20 and workload["budget"]["faults"]==37
         and workload["budget"]["callbacks"]==66 and workload["native_custody"]["state"]=="RELEASE_CONFIRMED"
         and not workload["formal_role_called"], "V822_COMPLETE_W")
    t01 = workload["t01"]
    held = {row["module"]:row for row in source_end["T01_holder"]}
    for name in ("_compression","bz2","lzma","shutil"):
        row = t01["consumed"][name]
        need(row["source_closed"] and all(row[k]==held[name][k] for k in ("path","identity","bytes","sha256")),
             "V822_T01_COHOLD:"+name)
    images = {row["path"]:row for row in t01["extension_images"]["rows"]}
    for name in ("_bz2","_lzma"):
        row = images[held[name]["path"]]
        need(row["identity"]==held[name]["identity"] and row["bytes"]==held[name]["bytes"]
             and row["same_ntstatus"]==0 and row["unmap_returned"] and row["source_closed"],
             "V822_T01_IMAGE:"+name)
    witness = workload["witness"]
    path = Path(witness["path"])
    need(path==HERE/"outputs"/"LOCAL_CONTROL_FLOW_WITNESS.jsonl" and witness["bytes"]<=524288,
         "V822_WITNESS_SCOPE")
    body = pin(path,witness["bytes"],witness["sha256"])
    records = [json.loads(line) for line in body.splitlines()]
    need(len(records)==20 and [row["variant_id"] for row in records]==workload["variants"]
         and len(set(workload["variants"]))==20 and all(row["result"]["status"]=="PASS" for row in records)
         and records[0]["variant_id"]=="R52-MF-T01/BASE" and records[0]["witness"]["V760_t01"]==t01,
         "V822_WITNESS_ROSTER")
    result = {"state":"PASS_ORDINARY_SAME_W_OBJECT_RETIREMENT_AND_COMPLETE_SYNTHETIC_SUITE",
              "issuer":i_end,"receiver":r_end,"issuer_window":issuer_window,"source_end":source_end,
              "workload":workload,"ordinary_starts":2,"protected_writes":0,"automatic_retries":0,
              "formal_R56_starts":0,"formal_native_starts":0}
    save(HERE/"fixture.actual.json",canonical(result)+b"\n")
    print(result["state"])


if __name__ == "__main__":
    parent_helper = ROOT / "G2_V750_R56_DUAL_ORIGIN_GRANT_RESOLVER_V1" / "check_dual_origin_grant.py"
    dependencies = json.loads((HERE / "fixture.dependencies.json").read_bytes())
    helper = definitions(parent_helper, dependencies["helper_bytes"], dependencies["helper_sha256"])
    if len(sys.argv) == 5 and sys.argv[1] == "--issuer":
        issue(helper, *sys.argv[2:])
    else:
        need(sys.argv[1:] == ["--one-ordinary-fixture"], "V822_FIXTURE_ARGUMENTS")
        parent(helper)
