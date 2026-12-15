"""Run the pinned W workload inside its authenticated ordinary parent chain."""

import _winapi as win
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ABI = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V941\g2_platform_abi.cp312-win_amd64.pyd")
ABI_SHA = "6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079"
IMAGE = ABI.parent.parent / "G2_R56_PY312_V2" / "python.exe"
CAP = 16384


def need(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def read_source(path, size, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and sha256(raw).hexdigest() == digest, "V824_W_SOURCE")
    return raw


class ControlLane:
    def __init__(self, handle):
        self.handle = handle
        self.read_requests = 0
        self.write_requests = 0
        self.peeks = 0

    def send(self, value):
        body = encode(value)
        need(0 < len(body) <= CAP, "V824_CONTROL_FRAME_WIDTH")
        packet = len(body).to_bytes(4, "little") + body
        self.write_requests += len(packet)
        need(win.WriteFile(self.handle, packet) == (len(packet), 0), "V824_CONTROL_WRITE")

    def receive(self):
        deadline = time.monotonic() + 8
        remaining_polls = 800

        def exact(width):
            nonlocal remaining_polls
            data = bytearray()
            while len(data) < width:
                need(remaining_polls > 0 and time.monotonic() < deadline, "V824_CONTROL_DEADLINE")
                remaining_polls -= 1
                self.peeks += 1
                count, _ = win.PeekNamedPipe(self.handle, 0)
                size = min(width - len(data), count)
                if not size:
                    time.sleep(.01)
                    continue
                self.read_requests += size
                body, status = win.ReadFile(self.handle, size)
                need(status == 0 and len(body) == size, "V824_CONTROL_READ")
                data.extend(body)
            return bytes(data)

        size = int.from_bytes(exact(4), "little")
        need(0 < size <= CAP, "V824_CONTROL_SIZE")
        raw = exact(size)
        value = json.loads(raw)
        need(isinstance(value, dict) and encode(value) == raw, "V824_CONTROL_ENCODING")
        return value

    def receipt(self):
        return {"transport_requested_reads": self.read_requests, "transport_writes": self.write_requests,
                "transport_peeks": self.peeks}


def open_endpoint(name, rights, narrowed):
    original = win.CreateFile(name, rights, 0, 0, 3, 0x00110000, 0)
    own = win.GetCurrentProcess()
    try:
        return win.DuplicateHandle(own, original, own, narrowed, False, 0)
    finally:
        win.CloseHandle(original)


def run(session, issuer_pid):
    need(Path(sys.executable) == IMAGE and sys.version_info[:3] == (3, 12, 14), "V824_W_RUNTIME")
    read_source(ABI, 34816, ABI_SHA)
    spec = importlib.util.spec_from_file_location("g2_platform_abi", ABI)
    abi = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(abi)
    ops = {name: index for index, name in enumerate(abi.API_NAMES)}
    prelude_calls = []

    def call(name, *args, read=0):
        prelude_calls.append((name, read))
        frame = abi.Frame()
        abi.invoke(frame, ops[name], args)
        observed = frame.snapshot()
        need(observed["stage"] == 2 and observed["opcode"] == ops[name], "V824_W_PRELUDE_NATIVE")
        frame.ack()
        return observed["raw_return"]

    marker = b"R56-V823-ORIGINAL-STDIN:W\n"
    need(sys.stdin.buffer.read(len(marker) + 1) == marker, "V824_W_ORIGINAL_STDIN")
    name = r"\\.\pipe\g2-r56-v825-" + session + "-w"
    control = win.CreateFile(name, 0xC0000000, 0, 0, 3, 0x00110000, 0)
    try:
        seen = bytearray(4)
        need(call("GetNamedPipeServerProcessId", control, seen, read=4) == 1
             and int.from_bytes(seen, "little") == issuer_pid, "V824_CONTROL_ISSUER")
        own = win.GetCurrentProcess()
        times = [bytearray(8) for _ in range(4)]
        pid = call("GetProcessId", own, read=4)
        need(pid == os.getpid() and call("GetProcessTimes", own, *times, read=32) == 1
             and not any(times[1]), "V824_W_BIRTH")
        birth = {"pid": pid, "created": str(int.from_bytes(times[0], "little"))}
        lane = ControlLane(control)
        lane.send({"step": "ROLE_CONNECTED", "role": "W", "birth": birth, "direct_parent": os.getppid(),
                   "original_stdin_sha256": sha256(marker).hexdigest()})
        authorization = lane.receive()
        need(authorization["step"] == "ROLE_AUTHORIZED" and authorization["role"] == "W"
             and authorization["issuer"]["pid"] == issuer_pid and authorization["parent"]["pid"] == os.getppid(),
             "V824_W_CONTROL_BOUND")
        component = authorization["component"]
        payload_ref = component["payload"]
        payload = read_source(Path(payload_ref["path"]), payload_ref["bytes"], payload_ref["sha256"])
        offer = open_endpoint(name + "-offer", 0x80000000, 0x120089)
        grant = open_endpoint(name + "-grant", 0x80000000, 0x120089)
        reply = open_endpoint(name + "-reply", 0x80000000, 0x120089)
        request = open_endpoint(name + "-request", 0x40000000, 0x120116)
        attempt = sha256((session + ":W").encode("ascii")).hexdigest()
        config = {"window": {"attempt": attempt, "offer_reader": offer, "grant_reader": grant},
                  "serial_reply": reply, "serial_request": request,
                  "parent_original": authorization["parent_original"], "issuer_original": authorization["issuer_original"],
                  "parent_birth": authorization["parent"], "issuer_birth": authorization["issuer"],
                  "output": str(HERE / "outputs"), "deadline": authorization["deadline"],
                  "certificate": authorization["certificate"], "source_rows": authorization["source_rows"],
                  "loader": component["loader"]["path"], "loader_bytes": component["loader"]["bytes"],
                  "loader_sha256": component["loader"]["sha256"], "overlay": component["overlay"],
                  "workload_helper": component["workload_helper"]["path"],
                  "worker_source_sha256": component["worker_source"]["sha256"]}
        scope = {"__name__": "_v824_same_w_payload", "__file__": payload_ref["path"],
                 "_FIXTURE_CONFIG": config, "_FIXTURE_STDIN_VERIFIED": True}
        exec(compile(payload, payload_ref["path"], "exec", dont_inherit=True), scope)
        actual = scope["WORKLOAD_RECEIPT"]
        need(actual["state"] == "ACCEPTED_FIXTURE" and actual["image_proof"]["all_leases_closed"],
             "V824_W_COMPONENT")
        startup_wire = actual["used"]["grant_body_requests"] - 12
        need(startup_wire > 8 and actual["used"]["source_reads"] == 204 and actual["used"]["source_writes"] == 170,
             "V824_W_WIRE_ACCOUNT")
        prefix = {"role": "W", "file": component["worker_source"]["path"], "formal_gate_open": False,
                  "formal_role_main_called": False, "named_loader_charge": actual["loader_charge"],
                  "loader_file_requested": component["loader"]["bytes"] + 1,
                  "authenticated_edge": {"issuer": authorization["issuer"], "direct_parent": authorization["parent"],
                                         "attempt": attempt, "frame_read_bytes": startup_wire, "borrowed_closed": True,
                                         "combined_grant_and_final_named_calls": actual["used"]["grant_native_calls"]}}
        lane.send({"step": "ROLE_PREFIX_RECEIPT", "role": "W", "prefix": prefix})
        need(lane.receive() == {"step": "ROLE_FINISH", "role": "W"}, "V824_W_FINISH")
        sys.stdout.buffer.write(encode({"role": "W", "state": "FIXTURE_ROLE_COMPLETE", "prefix": prefix,
                                        "workload": actual["workload"], "images": len(actual["image_proof"]["matched"]),
                                        "image_proof": actual["image_proof"], "W_transport": actual["used"],
                                        "current_published_resolver_paths": actual["resolver_paths"],
                                        "W_prelude_named_calls": prelude_calls,
                                        "W_prelude_ABI_read_requests": 34817, "control": lane.receipt()}) + b"\n")
        sys.stdout.buffer.flush()
    finally:
        win.CloseHandle(control)


if __name__ == "__main__":
    need(len(sys.argv) == 5 and sys.argv[1:3] == ["--role", "W"], "V824_W_ARGUMENTS")
    run(sys.argv[3], int(sys.argv[4]))
