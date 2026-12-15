"""Exercise the exact startup lanes with ordinary, self-owned Windows children."""

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time
from types import ModuleType, SimpleNamespace
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1")
SDK = PROTECTED / "cc02_windows_host_1a8397bec67994ad.py"
REGISTRATION = PROTECTED / "authority_witness_registration_v729.py"
PEER = ROOT / "G2_V670_NATIVE_OBSERVER_AUTHORITY_CONNECT_V1" / "fresh_authority_endpoint.py"
LANE = HERE / "startup_peer_lane.py"
READ_CAP = 4096
STARTUP_SECONDS = 8

def need(condition, issue):
    if not condition:
        raise ValueError(issue)

def load(path, name, pin=None):
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    need(pin is None or digest == pin, "FIXTURE_PIN")
    module = ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def setup():
    sdk = load(SDK, "_v734_sdk", "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d")
    registration = load(REGISTRATION, "_v734_registration",
                        "db1169dd709cb85ec37ad8e377d3de694421bc9f405371c8a9e73102648110e4")
    peer = load(PEER, "_v734_peer", peer_digest())
    transport = load(LANE, "_v734_lane")
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=4096, work_read_bytes=1048576, work_write_bytes=65536,
                        tail_calls=256, tail_read_bytes=65536, tail_write_bytes=16384)
    api = sdk.Win32(sdk.new_budget(limits))
    own = SimpleNamespace(value=api.GetCurrentProcess(), closed=False)
    birth = api.fingerprint(own, expected_pid=api.GetProcessId(own.value))
    token = api.token(own)
    need(token["elevated"] == 0 and token["type"] == 1 and not token["appcontainer"], "FIXTURE_ORDINARY_TOKEN")
    return sdk, registration, peer, transport, api, birth

def peer_digest():
    readback = ROOT / "G2_V717_NATIVE_REBOUND_SUPPLEMENT_BINDER_V1" / "catalogue.binding.actual.json"
    raw = readback.read_bytes()
    need(sha256(raw).hexdigest() == "90d78a84ff3864a66f45c8834cf13c4c605dd60769e641a234fc2ee46dd30ccf", "FIXTURE_PEER_BASIS")
    row = json.loads(raw)["catalogue"]["authority_bootstrap_originals"]["ObserverAuthorityEndpoint"]
    return row["sha256"]

def make_lane(kit, pipe, original, birth, role, *, server_end):
    sdk, registration, peer, transport, api, _ = kit
    return transport.StartupPeerLane(sdk, api, registration, peer.verify_original_peer,
                                     pipe=pipe, peer=original, peer_birth=birth, actor=role,
                                     server_end=server_end, maximum_polls=512, interval_ns=10_000_000)

def child(role, payload):
    kit = setup()
    sdk, registration, peer, _, api, own = kit
    outer = payload["outer"]
    deadline = min(api.budget.work_until_ns, sdk.moment_ns() + STARTUP_SECONDS * 1_000_000_000)
    with ExitStack() as held:
        api.budget.charge("fixture_parent_query_open")
        parent = held.enter_context(sdk.OwnedHandle(api, api.OpenProcess(0x101000, False, outer["pid"]), "fixture_parent"))
        endpoint = peer.ObserverAuthorityEndpoint(sdk, api, payload["endpoint"])
        client = endpoint.connect(held, parent, outer, deadline)
        lane = make_lane(kit, client, parent, outer, role, server_end=False)
        if role == "authority":
            value = {"manager_birth": payload["manager"], "authority_birth": own, "endpoints": payload["endpoints"],
                     "listener_acl": {name: {"descriptor_sha256": "e" * 64, "ordinary_maximum": 0}
                                      for name in payload["endpoints"]}}
            lane.step("send", "ready", deadline, value)
        else:
            value = lane.step("receive", "activate", deadline)
            need(value["plan"]["path"] == payload["fixture_plan"], "FIXTURE_ONLY")
            lane.step("send", "ack", deadline, {"manager_birth": own, "plan_sha256": value["plan"]["sha256"]})
        need(sys.stdin.buffer.read(1) == b"X", "FIXTURE_EXPECTED_RELEASE")
    need(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_ROLE_HANDLES")
    print(json.dumps({"role": role, "birth": own, "control_steps": lane.index,
                      "retained": False, "meter": api.budget.snapshot()}, ensure_ascii=True), flush=True)

def server(sdk, api, held, name):
    api.budget.charge("fixture_create_local_named_byte_pipe")
    raw = api.CreateNamedPipeW(name, 3 | 0x80000, 1 | 8, 1, 8192, 8192, 1000, None)
    return held.enter_context(sdk.OwnedHandle(api, raw, "fixture_server_pipe"))

def connected(sdk, api, pipe, original, deadline):
    while sdk.moment_ns() < deadline:
        api.budget.charge("fixture_connect_no_wait")
        success = api.ConnectNamedPipe(pipe.value, None)
        error = ctypes.get_last_error() if not success else 0
        if success or error == 535:
            return
        need(error == 536 and not api.wait(original, 0), "FIXTURE_CONNECT")
        time.sleep(0.01)
    raise ValueError("FIXTURE_CONNECT_DEADLINE")

def bounded_drain(stream):
    data = stream.read(READ_CAP + 1)
    need(len(data) <= READ_CAP and stream.read(1) == b"", "FIXTURE_STREAM_CAP")
    return data

def launch(role, payload, api, io, actors):
    args = [sys.executable, "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__).resolve()),
            "--child", role, json.dumps(payload, ensure_ascii=True, separators=(",", ":"))]
    process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               close_fds=True, creationflags=8)
    original = SimpleNamespace(value=int(process._handle), closed=False)
    row = {"process": process, "original": original}
    actors[role] = row
    row["stdout"] = io.submit(bounded_drain, process.stdout)
    row["stderr"] = io.submit(bounded_drain, process.stderr)
    row["birth"] = api.fingerprint(original, expected_pid=process.pid)
    need(not api.wait(original, 0), "FIXTURE_BIRTH_LIVE")
    return row

def archive(api, row, role, *, success):
    process, original = row["process"], row["original"]
    need(api.wait(original, 0, tail=True), "FIXTURE_ORIGINAL_TERMINAL")
    terminal = api.terminal_fingerprint(original, row["birth"]) if "birth" in row else None
    code = api.exit_code(original)
    stdout, stderr = row["stdout"].result(3), row["stderr"].result(3)
    receipt = {}
    if success:
        need(code == process.returncode == 0 and not stderr, "FIXTURE_CHILD_TERMINAL")
        receipt = json.loads(stdout)
        need(receipt["role"] == role and receipt["birth"] == row["birth"] and not receipt["retained"], "FIXTURE_CHILD_RECEIPT")
    process._handle.Close()
    original.closed = True
    return {"birth": row.get("birth"), "terminal": terminal, "exit_code": code, "original_close_returned": True,
            "stdout_EOF": True, "stderr_EOF": True, "stdout_base64": base64.b64encode(stdout).decode("ascii"),
            "stderr_base64": base64.b64encode(stderr).decode("ascii"), "child_meter": receipt.get("meter"),
            "control_steps": receipt.get("control_steps")}

def fixture():
    kit = setup()
    sdk, _, _, _, api, outer = kit
    start = sdk.moment_ns()
    deadline = min(api.budget.work_until_ns, start + STARTUP_SECONDS * 1_000_000_000)
    endpoints = {"control": r"\\.\pipe\g2-native-authority-v670-" + uuid.uuid4().hex,
                 "observer": r"\\.\pipe\g2-native-authority-v670-" + uuid.uuid4().hex,
                 "witness": r"\\.\pipe\g2-native-commit-v684-" + uuid.uuid4().hex}
    fixture_plan = str(HERE / "NONEXISTENT_ACTIVATION_FIXTURE.json")
    need(not Path(fixture_plan).exists(), "FIXTURE_NO_PLAN_FILE")
    listeners = {role: r"\\.\pipe\g2-native-authority-v670-" + uuid.uuid4().hex for role in ("manager", "authority")}
    actors = {}
    archived = {}
    failure = None
    with ExitStack() as held, ThreadPoolExecutor(max_workers=4) as io:
        transport = {role: server(sdk, api, held, name) for role, name in listeners.items()}
        try:
            m = launch("manager", {"outer": outer, "endpoint": listeners["manager"], "fixture_plan": fixture_plan}, api, io, actors)
            a = launch("authority", {"outer": outer, "endpoint": listeners["authority"],
                                     "manager": m["birth"], "endpoints": endpoints}, api, io, actors)
            for role, row in actors.items():
                connected(sdk, api, transport[role], row["original"], deadline)
            before = api.budget.snapshot()
            rejected = make_lane(kit, transport["authority"], m["original"], m["birth"], "authority", server_end=True)
            try:
                rejected.step("receive", "ready", deadline)
            except ValueError as exc:
                need(str(exc) == "AUTHORITY_ENDPOINT_PEER_PID" and rejected.uncertain and rejected.index == 0,
                     "FIXTURE_NEGATIVE_BINDING")
            else:
                raise ValueError("FIXTURE_WRONG_ORIGINAL_ACCEPTED")
            after = api.budget.snapshot()
            need(after["read_requests"] - before["read_requests"] == 8, "FIXTURE_WRONG_PEER_READ_PREFIX")
            parent_authority = make_lane(kit, transport["authority"], a["original"], a["birth"], "authority", server_end=True)
            ready = parent_authority.step("receive", "ready", deadline)
            need(ready["manager_birth"] == m["birth"] and ready["authority_birth"] == a["birth"], "FIXTURE_JOINED_READY")
            parent_manager = make_lane(kit, transport["manager"], m["original"], m["birth"], "manager", server_end=True)
            reference = {"path": fixture_plan, "identity": "0" * 48, "bytes": 1, "sha256": sha256(b"X").hexdigest()}
            parent_manager.step("send", "activate", deadline,
                                {"plan": reference, "authority_birth": a["birth"], "control_endpoint": endpoints["control"]})
            ack = parent_manager.step("receive", "ack", deadline)
            need(ack == {"manager_birth": m["birth"], "plan_sha256": reference["sha256"]}, "FIXTURE_ACK")
            needs = {"authority": 1, "manager": 2}
            for row in actors.values():
                row["process"].stdin.write(b"X")
                row["process"].stdin.close()
            for role, row in actors.items():
                row["process"].wait(4)
                archived[role] = archive(api, row, role, success=True)
                need(archived[role]["control_steps"] == needs[role], "FIXTURE_CHILD_STEPS")
        except Exception as error:
            failure = type(error).__name__ + ":" + str(error)[:384]
        finally:
            for role, row in actors.items():
                p = row["process"]
                if not p.stdin.closed:
                    p.stdin.close()
                try:
                    p.wait(9)
                    if not row["original"].closed:
                        archived[role] = archive(api, row, role, success=False)
                except Exception as error:
                    archived[role] = {"birth": row.get("birth"), "terminal": None,
                                      "issue": type(error).__name__, "original_close_returned": False}
                    failure = failure or "FIXTURE_CLOSE_UNKNOWN"
                finally:
                    p.stdout.close()
                    p.stderr.close()
    need(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_PARENT_CLOSE")
    return {
        "schema": "g2-v734-native-startup-peer-transport-control/1",
        "state": "PASS_ORDINARY_STARTUP_PEER_ORIGINALS_ONLY" if failure is None else "UNKNOWN_NO_RETRY",
        "issue": failure,
        "outer": outer,
        "startup_child_count": len(actors),
        "wrong_peer_control": ({"value": "AUTHORITY_ENDPOINT_PEER_PID", "prefix_requested_bytes": 8,
                                "frame_reads": 0, "release_attempted": False} if failure is None else None),
        "archives": archived, "outer_meter": api.budget.snapshot(),
        "fixture_plan_created": False, "protected_writes": 0, "formal_native_starts": 0,
        "formal_native_remaining": 1, "automatic_retries": 0,
    }

def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--child", nargs=2)
    args = cli.parse_args()
    if args.child:
        role, serialized = args.child
        child(role, json.loads(serialized))
        return
    target = HERE / "startup_transport.controls.actual.json"
    slot = HERE / "fixture.intent.json"
    need(not target.exists() and not slot.exists(), "FIXTURE_ALREADY_SPENT")
    with slot.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"state": "FIXTURE_SINGLE_ATTEMPT", "formal_native_starts": 0}, stream)
        stream.write("\n")
    try:
        result = fixture()
    except Exception as error:
        result = {"state": "UNKNOWN_NO_RETRY", "issue": type(error).__name__ + ":" + str(error)[:384],
                  "formal_native_starts": 0, "automatic_retries": 0}
    with target.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"state": result["state"], "issue": result.get("issue")}, ensure_ascii=False))
    if not result["state"].startswith("PASS_"):
        raise SystemExit(2)

if __name__ == "__main__":
    main()
