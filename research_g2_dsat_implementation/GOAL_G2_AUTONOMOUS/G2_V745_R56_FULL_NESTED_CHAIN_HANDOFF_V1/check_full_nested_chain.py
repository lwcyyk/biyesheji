"""Test three direct-parent original handoffs on separate local control lanes."""

import _winapi as win
import base64
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time
from uuid import uuid4


HERE = Path(__file__).resolve().parent
PULL = HERE.parent / "G2_V744_R56_NESTED_ORIGINAL_HANDOFF_V1" / "nested_original_pull.py"
ROLES = ("ROOT", "H", "L", "W")
CAP = 4096
IMAGE = Path(sys.executable)
PULL_SHA = "2da57b80082196888a32f57bd52745584668d222a3f7c29d6e3d5857b72c30fb"


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


need(sha256(PULL.read_bytes()).hexdigest() == PULL_SHA, "CHAIN_PULL_PIN")
API = runpy.run_path(str(PULL))
KERNEL, H, D, P = (API[k] for k in ("KERNEL", "H", "D", "P"))
BOOL = ctypes.c_int


def bind(name, result, *args):
    return API["bind"](KERNEL, name, result, *args)


create_named = bind("CreateNamedPipeW", H, ctypes.c_wchar_p, D, D, D, D, D, D, P)
connect_named = bind("ConnectNamedPipe", BOOL, H, P)
pipe_mode = bind("SetNamedPipeHandleState", BOOL, H, P, P, P)
client_pid = bind("GetNamedPipeClientProcessId", BOOL, H, P)
server_pid = bind("GetNamedPipeServerProcessId", BOOL, H, P)
peek = bind("PeekNamedPipe", BOOL, H, P, D, P, P, P)


def encoded(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def name(session, role):
    return r"\\.\pipe\g2-r56-v745-" + session + "-" + role.lower()


def nowait(pipe):
    mode = D(1)
    need(pipe_mode(pipe, ctypes.byref(mode), None, None), "CHAIN_BYTE_NOWAIT")


class Lane:
    def __init__(self, handle):
        self.handle = handle
        self.read_requests = 0
        self.write_requests = 0
        self.peeks = 0

    def expect_peer(self, query, expected):
        seen = D()
        need(query(self.handle, ctypes.byref(seen)) and seen.value == expected, "CHAIN_ACTUAL_PIPE_PEER")

    def send(self, value):
        body = encoded(value)
        need(0 < len(body) <= CAP, "CHAIN_FRAME_SIZE")
        packet = len(body).to_bytes(4, "little") + body
        self.write_requests += len(packet)
        need(win.WriteFile(self.handle, packet) == (len(packet), 0), "CHAIN_FRAME_SHORT_WRITE")

    def receive(self):
        end = time.monotonic() + 8
        polls = 0

        def exact(n):
            nonlocal polls
            data = bytearray()
            while len(data) < n:
                need(time.monotonic() < end and polls < 800, "CHAIN_FRAME_WAIT_BOUND")
                polls += 1
                self.peeks += 1
                available = D()
                need(peek(self.handle, None, 0, None, ctypes.byref(available), None), "CHAIN_FRAME_PEEK")
                if not available.value:
                    time.sleep(0.01)
                    continue
                width = min(n - len(data), available.value)
                piece, status = win.ReadFile(self.handle, width)
                self.read_requests += width
                need(status == 0 and len(piece) == width, "CHAIN_FRAME_SHORT_READ")
                data.extend(piece)
            return bytes(data)

        size = int.from_bytes(exact(4), "little")
        need(0 < size <= CAP, "CHAIN_FRAME_RECEIVED_WIDTH")
        raw = exact(size)
        obj = json.loads(raw)
        need(type(obj) is dict and encoded(obj) == raw, "CHAIN_FRAME_FORMAT")
        return obj

    def meter(self):
        return {"transport_requested_reads": self.read_requests, "transport_writes": self.write_requests,
                "transport_peeks": self.peeks}


def accept(lane):
    end = time.monotonic() + 8
    while time.monotonic() < end:
        if connect_named(lane.handle, None):
            return
        status = ctypes.get_last_error()
        if status == 535:
            return
        need(status == 536, "CHAIN_CONNECT_UNKNOWN")
        time.sleep(0.01)
    raise ValueError("CHAIN_CONNECT_DEADLINE")


def stdio_marker(role):
    return ("R56-V745-ORIGINAL-STDIN:" + role + "\n").encode("ascii")


def spawn(role, session, issuer_pid):
    args = [str(IMAGE), "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__)), "--role", role, session, str(issuer_pid)]
    proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            close_fds=True, creationflags=8)
    marker = stdio_marker(role)
    need(proc.stdin.write(marker) == len(marker), "CHAIN_ORIGINAL_STDIN_WRITE")
    proc.stdin.close()
    return proc


def drain(stream):
    data = stream.read(CAP + 1)
    need(len(data) <= CAP and stream.read(1) == b"", "CHAIN_STREAM_CAP")
    stream.close()
    return data


def streams(proc):
    out, err = drain(proc.stdout), drain(proc.stderr)
    return {"stdout_b64": base64.b64encode(out).decode("ascii"), "stderr_b64": base64.b64encode(err).decode("ascii"),
            "stdout_EOF": True, "stderr_EOF": True}


def role_program(role, session, issuer_pid):
    expected = stdio_marker(role)
    original_bootstrap = sys.stdin.buffer.read(len(expected) + 1)
    need(original_bootstrap == expected, "CHAIN_ORIGINAL_STDIN_PRESERVED")
    endpoint = win.CreateFile(name(session, role), 0xC0000000, 0, 0, 3, 0x00110000, 0)
    try:
        nowait(endpoint)
        lane = Lane(endpoint)
        lane.expect_peer(server_pid, issuer_pid)
        lane.send({"step": "ROLE_CONNECTED", "role": role, "birth": API["live_birth"](win.GetCurrentProcess()),
                   "direct_parent": os.getppid(), "original_stdin_sha256": sha256(original_bootstrap).hexdigest()})
        need(lane.receive() == {"step": "ROLE_AUTHORIZED", "role": role}, "CHAIN_ROLE_AUTHORIZATION")
        if role != "W":
            child_role = ROLES[ROLES.index(role)+1]
            child = spawn(child_role, session, issuer_pid)
            creation = int(child._handle)
            birth = API["live_birth"](creation)
            lane.send({"step": "OFFER_CHILD", "role": child_role, "birth": birth, "creation_original": creation})
            need(lane.receive() == {"step": "CHILD_ORIGINALS_HELD", "role": child_role, "birth": birth}, "CHAIN_CHILD_ACK")
            need(API["live_birth"](creation) == birth, "CHAIN_CHILD_LIVE_BEFORE_ORIGINAL_CLOSE")
            child._handle.Close()
            # This wrapper has transferred wait/exit ownership to the issuer.
            child._child_created = False
            lane.send({"step": "PARENT_CREATION_ORIGINAL_CLOSED", "role": child_role, "birth": birth})
            captured = streams(child)
            lane.send({"step": "CHILD_STREAMS", "role": child_role, **captured})
        need(lane.receive() == {"step": "ROLE_FINISH", "role": role}, "CHAIN_ROLE_FINISH")
        sys.stdout.buffer.write(encoded({"role": role, "state": "FIXTURE_ROLE_COMPLETE", "control": lane.meter()})+b"\n")
        sys.stdout.buffer.flush()
    finally:
        win.CloseHandle(endpoint)


def acknowledge(lane, role, birth, parent):
    accept(lane)
    lane.expect_peer(client_pid, birth["pid"])
    receipt = lane.receive()
    need(receipt == {"step": "ROLE_CONNECTED", "role": role, "birth": birth, "direct_parent": parent["pid"],
                     "original_stdin_sha256": sha256(stdio_marker(role)).hexdigest()}, "CHAIN_ROLE_BOOTSTRAP_SCOPE")
    return receipt


def validated_streams(value, role):
    need(value["stdout_EOF"] and value["stderr_EOF"] and not value["stderr_b64"], "CHAIN_DUAL_EOF")
    expected = json.loads(base64.b64decode(value["stdout_b64"], validate=True))
    need(expected["role"] == role and expected["state"] == "FIXTURE_ROLE_COMPLETE", "CHAIN_RAW_ROLE_SCOPE")
    return expected


def main():
    result_path = HERE / "nested_chain.actual.json"
    need(not result_path.exists(), "CHAIN_SCOPE_ALREADY_USED")
    with (HERE / "fixture.intent.json").open("x", encoding="utf-8") as stream:
        json.dump({"scope":"ordinary four-deep original custody", "formal_R56_starts":0, "automatic_retries":0}, stream)
    session = uuid4().hex
    issuer = win.GetCurrentProcess()
    issuer_birth = API["live_birth"](issuer)
    outcomes = {}
    edges = {}
    roots = {}
    caps = {}
    retained = {}
    with ExitStack() as listeners:
        lanes = {}
        for role in ROLES:
            value = create_named(name(session, role), 3|0x80000, 1|8, 1, 8192, 8192, 1000, None)
            need(value and value != ctypes.c_void_p(-1).value, "CHAIN_LISTENER_CREATE")
            listeners.callback(win.CloseHandle, value)
            lanes[role] = Lane(value)
        root = spawn("ROOT", session, issuer_birth["pid"])
        original = int(root._handle)
        roots["ROOT"] = API["live_birth"](original)
        caps["ROOT"] = win.DuplicateHandle(issuer, original, issuer, API["QUERY_WAIT_DUP_PARENT"], False, 0)
        listeners.callback(win.CloseHandle, caps["ROOT"])
        outcomes["ROOT"] = {"connected": acknowledge(lanes["ROOT"], "ROOT", roots["ROOT"], issuer_birth)}
        for index in range(len(ROLES)-1):
            role, child = ROLES[index:index+2]
            lane = lanes[role]
            need(API["live_birth"](caps[role]) == roots[role], "CHAIN_PARENT_ORIGINAL_BEFORE_RELEASE")
            lane.send({"step": "ROLE_AUTHORIZED", "role": role})
            offer = lane.receive()
            need(offer["step"] == "OFFER_CHILD" and offer["role"] == child, "CHAIN_CHILD_OFFER")
            pull = API["OriginalPull"](caps[role], roots[role], IMAGE)
            verified = pull.pull(offer["creation_original"], offer["birth"])
            roots[child] = verified["birth"]
            retained[child] = pull
            if child != "W":
                # Retain the capability for that next parent separately from the query/wait copy.
                caps[child] = win.DuplicateHandle(caps[role], offer["creation_original"], issuer,
                                                 API["QUERY_WAIT_DUP_PARENT"], False, 0)
                listeners.callback(win.CloseHandle, caps[child])
                need(API["granted_access"](caps[child]) == API["QUERY_WAIT_DUP_PARENT"]
                     and API["live_birth"](caps[child]) == roots[child], "CHAIN_NEXT_PARENT_TABLE_CAPABILITY")
            lane.send({"step": "CHILD_ORIGINALS_HELD", "role": child, "birth": roots[child]})
            closed = lane.receive()
            need(closed == {"step": "PARENT_CREATION_ORIGINAL_CLOSED", "role": child, "birth": roots[child]}, "CHAIN_PARENT_CLOSE_FRAME")
            held = pull.terminal_and_close(0)
            need(held == {"state": "ORIGINAL_STILL_LIVE", "original_closed": False}, "CHAIN_CHILD_STILL_HELD")
            edges[role + "->" + child] = {"verified_child": verified, "parent_original_close_confirmed": True,
                                         "retained_child_still_live": True, "issuer_has_relay_capability": child != "W"}
            outcomes[child] = {"connected": acknowledge(lanes[child], child, roots[child], roots[role])}
        lanes["W"].send({"step": "ROLE_AUTHORIZED", "role": "W"})
        for index in range(len(ROLES)-1, 0, -1):
            child, role = ROLES[index], ROLES[index-1]
            lanes[child].send({"step": "ROLE_FINISH", "role": child})
            end = retained[child].terminal_and_close(8000)
            need(end["exit_code"] == 0 and end["original_closed"], "CHAIN_CHILD_TERMINAL")
            data = lanes[role].receive()
            need(data["step"] == "CHILD_STREAMS" and data["role"] == child, "CHAIN_CHILD_STREAMS_SCOPE")
            outcomes[child].update(original_end=end, streams=data, role_receipt=validated_streams(data, child))
        lanes["ROOT"].send({"step": "ROLE_FINISH", "role": "ROOT"})
        root.wait(timeout=8)
        root_terminal = API["snapshot"](original)
        need(root.returncode == 0 and root_terminal["pid"] == roots["ROOT"]["pid"]
             and root_terminal["created"] == roots["ROOT"]["created"] and API["wait"](original, 0) == 0,
             "CHAIN_ROOT_TERMINAL")
        root._handle.Close()
        data = streams(root)
        outcomes["ROOT"].update(original_end={"terminal": root_terminal, "exit_code": 0, "original_closed": True},
                                streams=data, role_receipt=validated_streams(data, "ROOT"))
        measures = {role: lane.meter() for role, lane in lanes.items()}
    result = {"state": "PASS_ORDINARY_FOUR_LEVEL_NESTED_CHAIN_ONLY", "issuer": issuer_birth,
              "roles": outcomes, "edges": edges, "issuer_side_control_counters": measures,
              "all_issuer_relay_capabilities_and_listeners_closed": True,
              "ordinary_fixture_starts": 4, "formal_starts": 0, "protected_writes": 0, "automatic_retries": 0}
    with result_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(result["state"])


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--role":
        role_program(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else:
        need(len(sys.argv) == 1, "CHAIN_FIXTURE_ARGUMENTS")
        main()
