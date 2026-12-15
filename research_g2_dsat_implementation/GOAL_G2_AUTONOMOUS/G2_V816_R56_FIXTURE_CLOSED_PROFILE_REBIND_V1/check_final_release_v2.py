"""One ordinary two-origin grant and its genuine issuer-owned final-release pipe."""

import _winapi as win
from contextlib import ExitStack
import ctypes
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
ATTEMPT = "815".rjust(64, "0")
RELEASE = bytes((1, 0, 0, 0)) + b"CLOSE-OK"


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
    sys.stdout.buffer.write(canonical(value) + b"\n")
    sys.stdout.buffer.flush()


def make_server(helper, name):
    value = helper["server"](name, 2 | 0x80000, 8, 1, CAP, CAP, 1000, None)
    need(value and value != ctypes.c_void_p(-1).value, "V815_SERVER")
    return value


def connect(helper, value):
    need(helper["connect"](value, None) or ctypes.get_last_error() == 535, "V815_CONNECT")


def send(handle, payload):
    need(win.WriteFile(handle, payload) == (len(payload), 0), "V815_SEND")


def issue(helper, grant_name, reply_name):
    with ExitStack() as stack:
        grant = make_server(helper, grant_name)
        stack.callback(win.CloseHandle, grant)
        reply = make_server(helper, reply_name)
        stack.callback(win.CloseHandle, reply)
        emit({"listening": helper["API"]["live_birth"](win.GetCurrentProcess())})
        connect(helper, grant)
        connect(helper, reply)
        packet = json.loads(sys.stdin.buffer.readline(CAP))
        raw = canonical(packet)
        send(grant, len(raw).to_bytes(4, "little") + raw)
        send(reply, RELEASE)
        emit({"grant_bytes": len(raw) + 4, "final_release_bytes": len(RELEASE)})
        need(sys.stdin.buffer.read(1) == b"X", "V815_ISSUER_EXIT_RELEASE")


def receive(config):
    need(Path(sys.executable) == PY312 and sys.version_info[:3] == (3, 12, 14), "V815_CP312")
    pin(ABI, 34816, "6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079")
    spec = importlib.util.spec_from_file_location("g2_platform_abi", ABI)
    abi = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(abi)
    source = ROOT / "G2_V815_R56_AUTHENTICATED_FINAL_RELEASE_V1"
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
    arguments.update(read_pipe=win.ReadFile, reserve=reserve, deadline=monotonic() + 5, maximum_polls=128)
    route = {key: fixture_only for key in ("observe_originals", "reserve_serial_window", "acquire_source", "release_source")}
    route["reply_reader"] = config["reply_reader"]
    resolver = ar["AuthenticatedSerialResolver"](role="W", expected_window=window, reader_type=rc["GrantReader"],
                                                  reader_arguments=arguments, serial_routes=route, descendant_control=None)
    handles = [config[key] for key in ("offer_reader", "grant_reader", "reply_reader", "parent_original", "issuer_original")]
    with ExitStack() as originals:
        for value in handles:
            originals.callback(win.CloseHandle, value)
        binding, _ = resolver("W", window, abi)
        need(binding["offer_bytes"] == canonical({"kind": "V815_FIXED_SYNTHETIC_OFFER"}), "V815_OFFER")
        before_release = len(calls)
        final = binding["receive_final_release"](12)
        need(final == RELEASE and resolver.reader.final_release_state == "ISSUER_FINAL_RELEASE_BYTES_READY",
             "V815_FINAL_RELEASE")
        finished = len(calls)
        retry = None
        try:
            binding["receive_final_release"](12)
        except ValueError as error:
            retry = str(error)
        need(retry == "R56_FINAL_RELEASE_ALREADY_SPENT_OR_UNBOUND" and len(calls) == finished,
             "V815_DUPLICATE_RELEASE")
    emit({"state": "AUTHENTICATED_GRANT_AND_FINAL_RELEASE", "final_release_hex": final.hex(),
          "final_reader_calls": calls[before_release:], "grant_reader_calls": calls[:before_release],
          "retry": retry, "borrowed_handle_closes": len(handles), "formal_role_called": False})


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
         and int(original["exited"]) > 0 and not err and len(out) <= CAP, "V816_TERMINAL:" + label)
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
    prefix = r"\\.\pipe\g2-v815-" + uuid4().hex
    offer_name, grant_name, reply_name = (prefix + "-" + part for part in ("offer", "grant", "reply"))
    flags = ["-I", "-S", "-B", "-u", "-X", "utf8"]
    options = {"stdin": subprocess.PIPE, "stdout": subprocess.PIPE, "stderr": subprocess.PIPE, "bufsize": 0,
               "close_fds": True, "creationflags": subprocess.CREATE_NO_WINDOW}
    save(HERE / "fixture.execution.intent.json", canonical({"ordinary_issuer_max": 1, "ordinary_receiver_max": 1,
                                                           "formal_starts": 0, "automatic_retries": 0}) + b"\n")
    with ExitStack() as owner, ExitStack() as copies:
        offer_server = make_server(helper, offer_name)
        owner.callback(win.CloseHandle, offer_server)
        issuer = subprocess.Popen([sys.executable, *flags, path, "--issuer", grant_name, reply_name], **options)
        issuer_prelude = []
        owner.callback(preserve_if_open, issuer, helper, "issuer", issuer_prelude)
        issuer_birth = helper["API"]["live_birth"](int(issuer._handle))
        first = read_line(issuer)
        issuer_prelude.append(first)
        need(json.loads(first) == {"listening": issuer_birth}, "V815_ISSUER_BIRTH")

        def inherit(handle, access):
            result = win.DuplicateHandle(own, handle, own, access, True, 0)
            copies.callback(win.CloseHandle, result)
            return result

        config = {"attempt": ATTEMPT, "parent_birth": parent_birth, "issuer_birth": issuer_birth}
        for tag, name in (("offer_reader", offer_name), ("grant_reader", grant_name), ("reply_reader", reply_name)):
            value = win.CreateFile(name, 0x80000000, 0, 0, 3, 0x00110000, 0)
            copies.callback(win.CloseHandle, value)
            config[tag] = inherit(value, 0x120089)
        connect(helper, offer_server)
        config["parent_original"] = inherit(own, 0x101000)
        config["issuer_original"] = inherit(int(issuer._handle), 0x101000)
        keys = ("offer_reader", "grant_reader", "reply_reader", "parent_original", "issuer_original")
        launch = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [config[key] for key in keys]})
        receiver = subprocess.Popen([str(PY312), *flags, path, "--receiver", canonical(config).decode()],
                                    startupinfo=launch, **options)
        owner.callback(preserve_if_open, receiver, helper, "receiver")
        receiver_birth = helper["API"]["live_birth"](int(receiver._handle))
        copies.close()
        offer = canonical({"kind": "V815_FIXED_SYNTHETIC_OFFER"})
        send(offer_server, len(offer).to_bytes(4, "little") + offer)
        grant = {"state": "R56_DESCENDANT_GRANT_BOUND", "role": "W", "attempt": ATTEMPT,
                 "recipient": receiver_birth, "offer_sha256": sha256(offer).hexdigest()}
        request = canonical(grant) + b"\n"
        need(issuer.stdin.write(request) == len(request), "V815_ISSUER_COMMAND")
        second = read_line(issuer)
        issuer_prelude.append(second)
        need(json.loads(second) == {"grant_bytes": len(request) + 3, "final_release_bytes": 12}, "V815_ISSUER_SENT")
        r_end, raw = terminal(receiver, helper, receiver_birth, b"", "receiver", b"X")
        i_end, _ = terminal(issuer, helper, issuer_birth, first + second, "issuer", b"X")
    receipt = json.loads(raw)
    need(receipt["state"] == "AUTHENTICATED_GRANT_AND_FINAL_RELEASE" and receipt["borrowed_handle_closes"] == 5
         and not receipt["formal_role_called"], "V815_RECEIVER_STATE")
    release_calls = receipt["final_reader_calls"]
    need(sum(width for name, width in release_calls if name == "grant.ReadFile") == 12
         and sum(name == "GetNamedPipeServerProcessId" for name, width in release_calls) == 2, "V815_FINAL_METER")
    result = {"state": "PASS_ORDINARY_AUTHENTICATED_FINAL_RELEASE", "issuer": i_end, "receiver": r_end,
              "parent_birth": parent_birth, "receiver_report": receipt, "ordinary_starts": 2,
              "formal_R56_starts": 0, "formal_native_starts": 0, "protected_writes": 0, "automatic_retries": 0}
    save(HERE / "fixture.actual.json", canonical(result) + b"\n")
    print(result["state"])


if __name__ == "__main__":
    parent_helper = ROOT / "G2_V750_R56_DUAL_ORIGIN_GRANT_RESOLVER_V1" / "check_dual_origin_grant.py"
    if len(sys.argv) == 3 and sys.argv[1] == "--receiver":
        receive(json.loads(sys.argv[2]))
    else:
        scope = json.loads((HERE / "fixture.dependencies.v2.json").read_bytes())
        helper = definitions(parent_helper, scope["helper_bytes"], scope["helper_sha256"])
        if len(sys.argv) == 4 and sys.argv[1] == "--issuer":
            issue(helper, *sys.argv[2:])
        else:
            need(sys.argv[1:] == ["--one-ordinary-fixture"], "V815_ARGUMENTS")
            parent(helper)
