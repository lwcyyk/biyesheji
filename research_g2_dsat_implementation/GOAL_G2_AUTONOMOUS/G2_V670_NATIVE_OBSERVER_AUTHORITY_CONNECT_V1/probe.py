"""Exercise the new observer-side open on owned local pipes."""

import argparse
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from types import ModuleType, SimpleNamespace
from uuid import uuid4
import _winapi


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "G2_V669_NATIVE_AUTHORITY_PIPE_PEER_ORIGIN_V1" / "probe.py"
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")


def load(path, expected, name):
    source = path.read_bytes()
    if sha256(source).hexdigest() != expected:
        raise ValueError("FIXTURE_SOURCE_CHANGED:" + path.name)
    module = ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(source, str(path), "exec"), module.__dict__)
    return module


def meter_delta(before, after):
    return {key: after[key] - before[key] for key in
            ("calls", "read_requests", "tail_calls", "tail_read_requests", "live_handles")}


def child(sdk, transport, expected_match, name, authority_value):
    api = sdk.Win32(sdk.new_budget(sdk.default_limits()))
    with ExitStack() as held:
        authority_process = held.enter_context(sdk.OwnedHandle(api, authority_value, "fixture_authority_original"))
        actual_expected_peer = authority_process if expected_match else SimpleNamespace(value=api.GetCurrentProcess())
        birth = api.fingerprint(actual_expected_peer, expected_pid=api.GetProcessId(actual_expected_peer.value))
        endpoint = transport.ObserverAuthorityEndpoint(sdk, api, name)
        deadline = min(api.budget.work_until_ns, sdk.moment_ns() + 5_000_000_000)
        before = api.budget.snapshot()
        issue = None
        sent = 0
        try:
            client = endpoint.connect(held, actual_expected_peer, birth, deadline)
        except ValueError as error:
            issue = str(error)
        after = api.budget.snapshot()
        with_refusal = api.budget.snapshot()
        try:
            endpoint.connect(held, actual_expected_peer, birth, deadline)
        except ValueError as error:
            retry_guard = str(error)
        else:
            raise ValueError("SECOND_OPEN_WAS_ISSUED")
        transport.require(retry_guard == "AUTHORITY_ENDPOINT_OPEN_ALREADY_ISSUED"
                          and with_refusal == api.budget.snapshot(), "RETRY_CHANGED_METER")
        if expected_match:
            transport.require(issue is None, "EXPECTED_MATCH_REFUSED")
            api.write(client, b"R")
            sent = 1
            transport.require(sys.stdin.buffer.read(1) == b"X", "FIXTURE_RELEASE_BYTE")
            client.close(tail=True)
        else:
            transport.require(issue == "AUTHORITY_ENDPOINT_PEER_PID", "WRONG_SERVER_WAS_ACCEPTED")
        report = {"pid": os.getpid(), "expected_authority": birth, "open_issued": endpoint.open_issued,
                  "open_meter": meter_delta(before, after), "issue": issue, "retry_guard": retry_guard,
                  "sent_bytes": sent, "connection_open_handles_after_close": api.budget.live_handles - 1}
    transport.require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_CHILD_CLOSE_UNKNOWN")
    report["all_handles_closed"] = True
    print(json.dumps(report, separators=(",", ":")), flush=True)


def case(sdk, transport, prior, expected_match, module_hash):
    api = sdk.Win32(sdk.new_budget(sdk.default_limits()))
    endpoint = r"\\.\pipe\g2-native-authority-v670-" + uuid4().hex
    with ExitStack() as held:
        value = prior.create_pipe(endpoint, prior.PIPE_ACCESS_DUPLEX_FIRST_INSTANCE,
                                  prior.PIPE_NOWAIT_REJECT_REMOTE, 1, 4096, 4096, 1000, None)
        server = held.enter_context(sdk.OwnedHandle(api, value, "fixture_authority_server"))
        owner = _winapi.GetCurrentProcess()
        monitor = _winapi.DuplicateHandle(owner, owner, owner, 0x101000, True, 0)
        try:
            startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [monitor]})
            proc = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-X", "utf8", str(Path(__file__)),
                                     module_hash, "--child", str(int(expected_match)), endpoint, str(monitor)],
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    startupinfo=startup, close_fds=True, creationflags=8)
        finally:
            _winapi.CloseHandle(monitor)
        with proc:
            try:
                original = SimpleNamespace(value=int(proc._handle))
                birth = api.fingerprint(original, expected_pid=proc.pid)
                transport.require(birth["exited"] == 0, "FIXTURE_ORIGINAL_BIRTH")
                server_peer = None
                if expected_match:
                    prior.wait_pipe(server.value, proc, connecting=True)
                    prior.wait_pipe(server.value, proc, connecting=False)
                    server_peer = transport.verify_original_peer(api, server, original, birth, server_end=True)
                stdout, stderr = proc.communicate(input=b"X", timeout=6)
                created, exited = prior.process_times(original.value)
                transport.require(int(created) == birth["created"] and int(exited) > 0
                                  and prior.get_pid(original.value) == proc.pid and proc.returncode == 0
                                  and len(stdout) <= 1536 and not stderr, "FIXTURE_ORIGINAL_TERMINAL")
                report = json.loads(stdout)
                transport.require(report["pid"] == proc.pid and report["all_handles_closed"]
                                  and report["open_issued"] and report["sent_bytes"] == int(expected_match)
                                  and report["connection_open_handles_after_close"] == 0,
                                  "FIXTURE_REPORT")
                if expected_match:
                    transport.require(report["expected_authority"]["pid"] == os.getpid()
                                      and server_peer == birth, "FIXTURE_BILATERAL_PEER")
                else:
                    available = wintypes.DWORD()
                    status = prior.peek_pipe(server.value, None, 0, None, ctypes.byref(available), None)
                    transport.require(available.value == 0 and not status and ctypes.get_last_error() in (109, 232, 233, 536),
                                      "WRONG_SERVER_CHANNEL_DID_NOT_CLOSE_EMPTY")
                return {"case": "direct_bilateral" if expected_match else "wrong_original",
                        "original_birth": birth, "server_verified_peer": server_peer, "exited": exited,
                        "original_exit": proc.returncode, "stdout_eof": True, "stderr_eof": True, "child": report}
            except BaseException:
                if proc.poll() is None:
                    proc.kill()
                    proc.communicate(timeout=6)
                raise
            finally:
                proc._handle.Close()


def save(leaf, body):
    with (HERE / leaf).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(body, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("module_hash")
    parser.add_argument("--child", nargs=3)
    args = parser.parse_args()
    sdk = load(SDK, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d", "_v670_sdk")
    transport = load(HERE / "fresh_authority_endpoint.py", args.module_hash, "_v670_endpoint")
    if args.child:
        mode, endpoint, authority = args.child
        transport.require(mode in ("0", "1"), "FIXTURE_CASE")
        child(sdk, transport, mode == "1", endpoint, int(authority))
        return 0
    prior = load(PRIOR, "d3b2c7715d4e8293e7cca309403ed257c3e9619fa4b05c4fa56f211b4a9d2157", "_v669_preflight")
    save("probe.intent.json", {"module_sha256": args.module_hash, "formal_native_starts": 0,
                               "fixed_cases": ["direct_bilateral", "wrong_original"]})
    result = {"state": "UNKNOWN_NO_RETRY", "formal_native_starts": 0, "formal_native_remaining": 1, "cases": []}
    try:
        for expected in (True, False):
            result["cases"].append(case(sdk, transport, prior, expected, args.module_hash))
        result["state"] = "PASS_OBSERVER_OPEN_ORIGINAL_PEERS_AND_EMPTY_WRONG_SERVER_REFUSAL"
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "message": str(error)[:256]}
    save("probe.actual.json", result)
    print(json.dumps({"state": result["state"], "cases": len(result["cases"])}))
    return 0 if result["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
