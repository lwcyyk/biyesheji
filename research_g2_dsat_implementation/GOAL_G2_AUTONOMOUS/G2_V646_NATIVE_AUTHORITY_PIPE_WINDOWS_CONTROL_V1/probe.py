"""Exercise the V645 reader on an ordinary self-owned Windows byte pipe."""

from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import threading
from types import SimpleNamespace as N
from uuid import uuid4


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CHANNEL = BASE / "G2_V645_NATIVE_AUTHORITY_REFERENCE_CHANNEL_V1" / "authority_reference_channel.py"
SDK_HELPER = BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1" / "probe.py"
PIPE_NOWAIT = 1


def require(value, issue):
    if not value:
        raise ValueError(issue)


def ref(path, body):
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def load(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, "FIXTURE_SOURCE_CHANGED")
    scope = {"__name__": "_v646_ordinary_fixture", "__file__": str(path)}
    exec(compile(raw, str(path), "exec"), scope)
    return scope, ref(path, raw)


def own_pipe(held, sdk, api):
    name = rf"\\.\pipe\g2-v646-ordinary-{uuid4().hex}"
    api.budget.charge("fixture_CreateNamedPipe")
    server = held.enter_context(sdk.OwnedHandle(
        api, api.CreateNamedPipeW(name, 3 | 0x80000, 9, 1, 4096, 4096, 1000, None), "fixture_pipe_server"))
    api.budget.charge("fixture_connect_client")
    client = held.enter_context(sdk.OwnedHandle(
        api, api.CreateFileW(name, 0xc0000000, 0, None, 3, 0, None), "fixture_pipe_client"))
    api.budget.charge("fixture_ConnectNamedPipe")
    connected = api.ConnectNamedPipe(server.value, None)
    require(connected or ctypes.get_last_error() == 535, "FIXTURE_PIPE_CONNECTION")
    return server, client


def pipe_mode(api, pipe):
    fn = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True).GetNamedPipeHandleStateW
    fn.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p, ctypes.c_void_p,
                   ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD)
    fn.restype = wintypes.BOOL
    mode = wintypes.DWORD()
    api.budget.charge("fixture_pipe_mode", read=4)
    api.win(fn(pipe.value, ctypes.byref(mode), None, None, None, None, 0), "fixture pipe mode")
    return mode.value


def set_nowait(api, pipe):
    mode = wintypes.DWORD(PIPE_NOWAIT)
    api.budget.charge("fixture_client_nowait")
    api.win(api.SetNamedPipeHandleState(pipe.value, ctypes.byref(mode), None, None), "fixture nowait")


class ReadFragment:
    def __init__(self, api, consumed):
        self.api = api
        self.budget = api.budget
        self.consumed = consumed
        self.rows = []

    def __getattr__(self, name):
        return getattr(self.api, name)

    def read(self, handle, amount):
        body = self.api.read(handle, amount)
        self.rows.append({"request": amount, "returned": len(body)})
        self.consumed[len(self.rows) - 1].set()
        return body


def fragment_fixture(channel_type, sdk, api):
    original = N(value=api.GetCurrentProcess())
    birth = api.fingerprint(original, expected_pid=os.getpid())
    response = {"sequence": 1, "action": "ordinary_fixture_ref", "value": {"scope": "public fixed bytes"}}
    framed = sdk.wire(response)
    chunks = [framed[:1], framed[1:4], framed[4:27], framed[27:]]
    with ExitStack() as held:
        server, client = own_pipe(held, sdk, api)
        default_mode = pipe_mode(api, client)
        set_nowait(api, client)
        observed_mode = pipe_mode(api, client)
        require(default_mode & 3 == 0 and observed_mode & 3 == 1, "FIXTURE_CLIENT_MODE_CHANGE")
        peer = wintypes.DWORD()
        api.budget.charge("fixture_server_process_pid", read=4)
        api.win(api.GetNamedPipeServerProcessId(client.value, ctypes.byref(peer)), "fixture peer PID")
        require(peer.value == birth["pid"], "FIXTURE_SERVER_ID")
        qualification_issue = None
        if birth["in_job"]:
            try:
                channel_type(sdk, api, client, original, birth, maximum_request=4096,
                             maximum_response=8192, maximum_polls=512, interval_ns=500_000)
            except ValueError as error:
                qualification_issue = str(error)
            require(qualification_issue == "AUTHORITY_REFERENCE_QUALIFIED_BIRTH_REQUIRED",
                    "FIXTURE_JOB_MUST_REFUSE_QUALIFICATION")

        consumed = [threading.Event() for _ in chunks]
        reader = ReadFragment(api, consumed)
        failures = []

        def feed():
            try:
                for part, observed in zip(chunks, consumed, strict=True):
                    api.write(server, part)
                    require(observed.wait(2.0), "FIXTURE_FRAGMENT_NOT_CONSUMED")
            except Exception as error:
                failures.append(str(error))
            finally:
                server.close(tail=True)

        writer = threading.Thread(target=feed)
        writer.start()
        try:
            transport = N(sdk=sdk, api=reader, pipe=client, polls_left=512,
                          bytes_left=len(framed), interval_ns=500_000)
            transport.check_time = channel_type.check_time.__get__(transport)
            end = min(api.budget.work_until_ns, sdk.moment_ns() + 2_000_000_000)
            head = channel_type.read_exact(transport, 4, end)
            body = channel_type.read_exact(transport, int.from_bytes(head, "little"), end)
            require(head + body == framed and json.loads(body) == response, "FIXTURE_EXACT_FRAME")
        finally:
            for marker in consumed:
                marker.set()
            writer.join()
        require(not failures and transport.bytes_left == 0, "FIXTURE_FRAGMENT_TRANSFER")
        available = wintypes.DWORD()
        api.budget.charge("fixture_terminal_peek", read=4, tail=True)
        end_ok = api.PeekNamedPipe(client.value, None, 0, None, ctypes.byref(available), None)
        error = 0 if end_ok else ctypes.get_last_error()
        require(error == 109 and available.value == 0, "FIXTURE_PEER_EOF")
    require(len(reader.rows) == 4, "FIXTURE_FRAGMENT_COUNT")
    return {"actual_peer_pid": peer.value, "actual_local_birth": birth, "initial_mode": default_mode,
            "explicit_mode": observed_mode, "formal_qualification_issue": qualification_issue,
            "wire_bytes": len(framed), "fragment_reads": reader.rows, "terminal_peek_win32": error,
            "actual_roles_started": 0}


def saturation_fixture(sdk, api):
    results = []
    body = ctypes.create_string_buffer(b"x" * 8192)
    with ExitStack() as held:
        _, client = own_pipe(held, sdk, api)
        set_nowait(api, client)
        require(pipe_mode(api, client) & 3 == 1, "FIXTURE_SATURATION_MODE")
        for _ in range(16):
            written = wintypes.DWORD()
            api.budget.charge("fixture_saturated_write", write=8192)
            ok = api.WriteFile(client.value, body, 8192, ctypes.byref(written), None)
            error = 0 if ok else ctypes.get_last_error()
            results.append({"requested": 8192, "reported": written.value, "ok": bool(ok), "error": error})
            if not ok or written.value != 8192:
                break
    require(results and (not results[-1]["ok"] or results[-1]["reported"] < 8192),
            "FIXTURE_FINITE_WRITE_SATURATION_UNOBSERVED")
    return results


def main():
    result_path = HERE / "windows_pipe.actual.json"
    require(not result_path.exists(), "FIXTURE_RECEIPT_ALREADY_PRESENT")
    local, candidate = load(CHANNEL, "287b4cd319582076d7b7ec1bc166f31362602334b9a1f0698748d7912c317ebe")
    helper, helper_ref = load(SDK_HELPER, "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60")
    sdk, sdk_ref = helper["actual_sdk"]()
    api = sdk.Win32(sdk.new_budget(sdk.default_limits()))
    token = api.token(N(value=api.GetCurrentProcess()))
    require(token["type"] == 1 and token["elevated"] == 0, "FIXTURE_ORDINARY_PRIMARY")
    fragments = fragment_fixture(local["AuthorityReferenceChannel"], sdk, api)
    fills = saturation_fixture(sdk, api)
    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_OWNED_HANDLES_REMAIN")
    receipt = {
        "schema": "g2-v646-real-nowait-byte-pipe-controls/1",
        "state": "ORDINARY_WIN32_FRAGMENT_REASSEMBLY_AND_SHORT_WRITE_OBSERVED",
        "candidate": candidate, "SDK": sdk_ref, "sdk_helper": helper_ref,
        "fixture": ref(Path(__file__), Path(__file__).read_bytes()),
        "scope": ref(HERE / "SCOPE.md", (HERE / "SCOPE.md").read_bytes()),
        "fragmentation": fragments, "saturation_writes": fills,
        "meter_before_result_write": api.budget.snapshot(),
        "actual_formal_authority_bound": False, "protected_writes": 0,
        "formal_native_starts": 0, "formal_native_remaining": 1, "qualified_for_dispatch": False,
    }
    raw = (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with result_path.open("xb") as f:
        require(f.write(raw) == len(raw), "FIXTURE_SHORT_RECEIPT_WRITE")
    print(json.dumps(ref(result_path, raw), ensure_ascii=False))


if __name__ == "__main__":
    main()
