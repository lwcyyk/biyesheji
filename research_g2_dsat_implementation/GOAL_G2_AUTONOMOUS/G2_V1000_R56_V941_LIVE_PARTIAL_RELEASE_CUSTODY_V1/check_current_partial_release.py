"""One ordinary issuer owns authorization, actual leases, and final release."""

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
ABI = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V941\g2_platform_abi.cp312-win_amd64.pyd")
CAP = 8192
RECEIPT_CAP = 16384
ATTEMPT = "1000".rjust(64, "0")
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
    specs = json.loads((HERE / "fixture.dependencies.json").read_bytes())["lease_dependencies"]
    lease = {name: definitions(Path(row["path"]), row["bytes"], row["sha256"])
             for name, row in specs.items()}
    api = helper["API"]
    own = win.GetCurrentProcess()
    holder_ref = json.loads((HERE / "fixture.dependencies.json").read_bytes())["current_source_holder"]
    holder = definitions(Path(holder_ref["path"]),holder_ref["bytes"],holder_ref["sha256"])
    with ExitStack() as stack:
        _, sources, source_bytes, identity, _, roster, source_reads = holder["hold_W_sources"](stack)
        need(len(sources) == COUNT, "V818_FIXED_SOURCES")
        grant = make_server(helper, grant_name)
        stack.callback(win.CloseHandle, grant)
        reply = make_server(helper, reply_name)
        reply_closed = False

        def close_reply():
            nonlocal reply_closed
            if not reply_closed:
                win.CloseHandle(reply)
                reply_closed = True

        stack.callback(close_reply)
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
            partial = body[:-1]
            send(reply, partial)
            costs["final_wire_bytes"] += len(partial)
            for _ in range(1024):
                costs["fixture_ack_peeks"] = costs.get("fixture_ack_peeks",0)+1
                if peek(until):
                    need(read(1,until)==b"F","V1000_PARTIAL_RELEASE_READ_ACK")
                    costs["fixture_ack_bytes"]=1
                    close_reply()
                    return False
                sleep(0.002)
            raise RuntimeError("V1000_ACK_WINDOW")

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
        need(channel["state"]=="UNKNOWN_NO_RETRY" and channel["window"]["completed"]==COUNT
             and channel["issue"]=="R56_ISSUER_FINAL_RELEASE_RETURN_UNKNOWN" and reply_closed
             and costs["final_wire_bytes"]==11 and costs["fixture_ack_bytes"]==1,
             "V1000_ISSUER_FIRST_FAILURE")
        need(sys.stdin.buffer.read(1) == b"X" and api["wait"](original, 0) == 0,
             "V818_ISSUER_RECIPIENT_TERMINAL_WAIT")
        terminal = api["snapshot"](original)
        need(terminal["pid"] == expected["pid"] and terminal["created"] == expected["created"]
             and int(terminal["exited"]) > 0, "V818_ISSUER_SAME_RECIPIENT_ORIGINAL")
        need(len(roster)==106 and all(identity(h)==row["identity"] for _,h,row in roster.values()),
             "V1000_CURRENT_SOURCE_FINAL_IDENTITY")
    emit({"held_through_recipient_terminal":True,"recipient_original":terminal,
          "source_originals_closed":106,"source_body_and_EOF_requested":source_bytes,"source_read_calls":source_reads})


def receive(config):
    need(Path(sys.executable) == PY312 and sys.version_info[:3] == (3, 12, 14), "V815_CP312")
    pin(ABI, 34816, "6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079")
    spec = importlib.util.spec_from_file_location("g2_platform_abi", ABI)
    abi = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(abi)
    source = ABI.parent
    rc = definitions(source / 'dual_origin_grant.py', 8404, '1e62b64b2c6f9cfbabbc6bf1fcefce73f7e426d8f2c6521e51cd3203eb8daf38')
    ar = definitions(source / 'authenticated_serial_resolver.py', 2959, 'b636caad0d06d6fa8635f868cd48e92c17b47b3a9dc7c9c15da1031806aae9cf')
    need(sys.stdin.buffer.read(1) == b"X" and sys.stdin.buffer.read(1) == b"", "V815_RECEIVER_RELEASE")
    calls = []

    def reserve(name, width):
        calls.append((name, width))
        return len(calls) <= 512

    def fixture_only(*args):
        raise RuntimeError("V815_LEASES_OUTSIDE_FIXTURE")

    window = {key: config[key] for key in ("attempt", "offer_reader", "grant_reader")}
    arguments = {key: config[key] for key in ("parent_original", "issuer_original", "parent_birth", "issuer_birth")}
    release_open = False
    final_pieces = bytearray()

    def read_wire(handle, width):
        body,status=win.ReadFile(handle,width)
        if release_open and handle==config["reply_reader"] and status==0:
            final_pieces.extend(body)
            need(len(final_pieces)<=11,"V1000_FINAL_PREFIX_WIDTH")
            if len(final_pieces)==11:
                reserve("fixture.ack.WriteFile",0)
                send(config["request_writer"],b"F")
        return body,status

    arguments.update(read_pipe=read_wire, reserve=reserve, deadline=config["deadline"], maximum_polls=256)
    route = {key: fixture_only for key in ("observe_originals", "reserve_serial_window", "acquire_source", "release_source")}
    route["reply_reader"] = config["reply_reader"]
    resolver = ar["AuthenticatedSerialResolver"](role="W", expected_window=window, reader_type=rc["GrantReader"],
                                                  reader_arguments=arguments, serial_routes=route, descendant_control=None)
    handles = [config[key] for key in ("offer_reader", "grant_reader", "reply_reader", "request_writer",
                                       "parent_original", "issuer_original")]
    with ExitStack() as originals:
        for value in handles:
            originals.callback(win.CloseHandle, value)
        binding, _ = resolver("W", window, abi)
        offer = json.loads(binding["offer_bytes"])
        need(offer["kind"] == "V818_ORDINARY_LEASE_WINDOW" and len(offer["rows"]) == COUNT, "V818_OFFER_ROWS")
        reader = resolver.reader
        before_leases = len(calls)
        observed = []

        def request_lease(verb, ordinal):
            width = 5
            reader.charge("serial.WriteFile", width)
            send(config["request_writer"], verb + ordinal.to_bytes(4, "little"))

        for ordinal, row in enumerate(offer["rows"], 1):
            request_lease(b"N", ordinal)
            lease = reader.exact(config["reply_reader"], 12)
            value = int.from_bytes(lease[4:], "little")
            need(int.from_bytes(lease[:4], "little") == ordinal and value > 0 and value not in handles,
                 "V818_LEASE_REPLY_ORDINAL")
            try:
                identity, standard = bytearray(24), bytearray(24)
                need(reader.access(value) == 0x120089
                     and reader.call("GetFileInformationByHandleEx", value, 18, identity, 24, read=24) == 1
                     and reader.call("GetFileInformationByHandleEx", value, 1, standard, 24, read=24) == 1,
                     "V818_LEASE_ACCESS")
                file_id = f'{int.from_bytes(identity[:8], "little"):016x}' + identity[8:].hex()
                need(file_id == row["identity"] and int.from_bytes(standard[8:16], "little") == row["bytes"]
                     and not any(standard[20:22]), "V818_LEASE_OBJECT")
            finally:
                reader.charge("serial.CloseHandle", 0)
                win.CloseHandle(value)
            request_lease(b"C", ordinal)
            observed.append({"ordinal": ordinal, "identity": file_id, "closed": True})
        before_release = len(calls)
        release_open = True
        try:
            binding["receive_final_release"](12)
        except ValueError as error:
            issue = str(error)
        else:
            raise RuntimeError("V1000_PARTIAL_RELEASE_UNEXPECTEDLY_ACCEPTED")
        need(issue=="R56_GRANT_FRAME_PEEK" and reader.final_release_state=="UNKNOWN_NO_RETRY"
             and bytes(final_pieces)==RELEASE[:-1],"V1000_RECEIVER_FINAL_REFUSAL")
        finished = len(calls)
    emit({"state":"UNKNOWN_NO_RETRY","issue":issue,"final_release_prefix_hex":final_pieces.hex(),
          "final_reader_calls":calls[before_release:finished],"grant_reader_calls":calls[:before_leases],
          "lease_reader_calls":calls[before_leases:before_release],"actual_leases":observed,
          "borrowed_handle_closes":len(handles),"formal_role_called":False})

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

    pin(PY312, 107312, "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869")
    own = win.GetCurrentProcess()
    parent_birth = helper["API"]["live_birth"](own)
    path = str(Path(__file__).resolve())
    prefix = r"\\.\pipe\g2-v1000-" + uuid4().hex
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
        receiver = subprocess.Popen([str(PY312), *flags, path, "--receiver", canonical(config).decode()],
                                    startupinfo=launch, **options)
        owner.callback(preserve_if_open, receiver, helper, "receiver")
        receiver_birth = helper["API"]["live_birth"](int(receiver._handle))
        copies.close()
        offer = canonical({"kind": "V818_ORDINARY_LEASE_WINDOW", "rows": initial["source_rows"]})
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
    need(receipt["state"] == "UNKNOWN_NO_RETRY" and receipt["issue"]=="R56_GRANT_FRAME_PEEK" and receipt["borrowed_handle_closes"] == 6
         and not receipt["formal_role_called"], "V815_RECEIVER_STATE")
    release_calls = receipt["final_reader_calls"]
    need(sum(width for name, width in release_calls if name == "grant.ReadFile") == 11
         and sum(name == "GetNamedPipeServerProcessId" for name, width in release_calls) == 1
         and sum(name == "fixture.ack.WriteFile" for name, width in release_calls) == 1, "V815_FINAL_METER")
    issuer_window, source_end = [json.loads(line) for line in issuer_tail.splitlines()]
    need(issuer_window["channel"]["window"]["completed"] == COUNT
         and not issuer_window["channel"]["final_release_returned"] and issuer_window["channel"]["final_release_attempted"]
         and issuer_window["lease_costs"]["retirement_probe"] == COUNT
         and len(issuer_window["retirements"]) == COUNT
         and all(not row["probe_returned"] and row["probe_error"] == 6
                 or row["probe_returned"] and row["comparison"] == {"same": False, "winerror": 1656}
                 and row["probe_close_returned"] is True for row in issuer_window["retirements"])
         and source_end["recipient_original"] == r_end["terminal"]
         and source_end["source_originals_closed"] == 106, "V818_ISSUER_EVIDENCE")
    need(receipt["actual_leases"] == [{"ordinal": index, "identity": row["identity"], "closed": True}
                                      for index, row in enumerate(initial["source_rows"], 1)],
         "V818_RECEIVER_LEASE_SCOPE")
    result = {"state": "LIVE_CURRENT_AUTHENTICATED_PARTIAL_RELEASE_REFUSED_AND_CLOSED", "issuer": i_end, "receiver": r_end,
              "issuer_window": issuer_window, "source_end": source_end,
              "parent_birth": parent_birth, "receiver_report": receipt, "ordinary_starts": 2,
              "formal_R56_starts": 0, "formal_native_starts": 0, "protected_writes": 0, "automatic_retries": 0}
    save(HERE / "fixture.actual.json", canonical(result) + b"\n")
    print(result["state"])


if __name__ == "__main__":
    parent_helper = ROOT / "G2_V750_R56_DUAL_ORIGIN_GRANT_RESOLVER_V1" / "check_dual_origin_grant.py"
    if len(sys.argv) == 3 and sys.argv[1] == "--receiver":
        receive(json.loads(sys.argv[2]))
    else:
        scope = json.loads((HERE / "fixture.dependencies.json").read_bytes())
        helper = definitions(parent_helper, scope["helper_bytes"], scope["helper_sha256"])
        if len(sys.argv) == 5 and sys.argv[1] == "--issuer":
            issue(helper, *sys.argv[2:])
        else:
            need(sys.argv[1:] == ["--one-ordinary-fixture"], "V815_ARGUMENTS")
            parent(helper)
