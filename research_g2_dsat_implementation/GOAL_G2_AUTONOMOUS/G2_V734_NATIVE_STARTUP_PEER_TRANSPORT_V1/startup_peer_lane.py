"""Carry one bounded Native startup exchange on an independently bound local pipe."""

import ctypes
from ctypes import wintypes
import json
import time


FRAME_CAP = 4096
READ_POLL_CAP = 512
ROLES = {"control", "observer", "witness"}
PARENT_STEPS = {
    "authority": (("receive", "ready"),),
    "manager": (("send", "activate"), ("receive", "ack")),
}


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def fixed_hex(value, width):
    return type(value) is str and len(value) == width and all(char in "0123456789abcdef" for char in value)


def startup_value(registration, action, value):
    def birth(row):
        return (registration.live_shape(row) and row["pid"] < 2**32 and row["created"] < 2**64
                and "\x00" not in row["image"])

    if type(value) is not dict:
        return False
    if action == "ready":
        if set(value) != {"manager_birth", "authority_birth", "endpoints", "listener_acl"}:
            return False
        endpoints, acl = value["endpoints"], value["listener_acl"]
        return (birth(value["manager_birth"]) and birth(value["authority_birth"])
                and type(endpoints) is dict and set(endpoints) == ROLES
                and registration.valid_endpoint(endpoints["control"])
                and registration.valid_endpoint(endpoints["observer"])
                and registration.valid_witness_endpoint(endpoints["witness"])
                and type(acl) is dict and set(acl) == ROLES
                and all(type(row) is dict and set(row) == {"descriptor_sha256", "ordinary_maximum"}
                        and fixed_hex(row["descriptor_sha256"], 64)
                        and type(row["ordinary_maximum"]) is int and 0 <= row["ordinary_maximum"] < 2**32
                        for row in acl.values()))
    if action == "activate":
        if set(value) != {"plan", "authority_birth", "control_endpoint"}:
            return False
        plan = value["plan"]
        return (birth(value["authority_birth"]) and registration.valid_endpoint(value["control_endpoint"])
                and type(plan) is dict and set(plan) == {"path", "identity", "bytes", "sha256"}
                and type(plan["path"]) is str and 0 < len(plan["path"]) <= 511 and "\x00" not in plan["path"]
                and fixed_hex(plan["identity"], 48) and fixed_hex(plan["sha256"], 64)
                and type(plan["bytes"]) is int and 0 < plan["bytes"] <= 131072)
    return (action == "ack" and set(value) == {"manager_birth", "plan_sha256"}
            and birth(value["manager_birth"]) and fixed_hex(value["plan_sha256"], 64))


class StartupPeerLane:
    """Borrow a connected nonblocking byte pipe and the process creation original.

    The outer path creates the server. Each role opens its own client endpoint.
    Original handles and pipe closure remain the caller's responsibility.
    """

    def __init__(self, sdk, api, registration, verify_original_peer, *, pipe, peer, peer_birth,
                 actor, server_end, maximum_polls, interval_ns):
        require(actor in PARENT_STEPS and type(server_end) is bool
                and type(maximum_polls) is int and 0 < maximum_polls <= READ_POLL_CAP
                and type(interval_ns) is int and 0 < interval_ns <= 100_000_000,
                "STARTUP_TRANSPORT_LIMITS")
        require(registration.live_shape(peer_birth) and not pipe.closed and not peer.closed,
                "STARTUP_TRANSPORT_ORIGINALS")
        self.sdk, self.api, self.registration, self.verify_original_peer = sdk, api, registration, verify_original_peer
        self.pipe, self.peer, self.peer_birth = pipe, peer, peer_birth.copy()
        self.server_end = server_end
        self.maximum_polls, self.interval_ns = maximum_polls, interval_ns
        steps = PARENT_STEPS[actor]
        self.steps = steps if server_end else tuple(("send" if op == "receive" else "receive", action) for op, action in steps)
        self.index = 0
        self.uncertain = False
        api.budget.charge("startup_pipe_state_symbol", calls=2)
        self.pipe_mode = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True).GetNamedPipeHandleStateW
        self.pipe_mode.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p,
                                   ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD)
        self.pipe_mode.restype = wintypes.BOOL

    def check_time(self, deadline):
        require(type(deadline) is int and self.sdk.moment_ns() < deadline <= self.api.budget.work_until_ns,
                "STARTUP_TRANSPORT_DEADLINE")

    def verify_link(self):
        require(not self.pipe.closed and not self.peer.closed, "STARTUP_TRANSPORT_ORIGINAL_CLOSED")
        self.verify_original_peer(self.api, self.pipe, self.peer, self.peer_birth, server_end=self.server_end)
        state = wintypes.DWORD()
        self.api.budget.charge("startup_pipe_mode", read=4)
        self.api.win(self.pipe_mode(self.pipe.value, ctypes.byref(state), None, None, None, None, 0),
                     "startup connected pipe mode")
        require(state.value & 3 == 1, "STARTUP_TRANSPORT_BYTE_NOWAIT")

    def read_exact(self, width, deadline):
        data = bytearray()
        while len(data) < width:
            self.check_time(deadline)
            require(self.polls_left > 0, "STARTUP_TRANSPORT_POLL_LIMIT")
            self.polls_left -= 1
            available = wintypes.DWORD()
            self.api.budget.charge("startup_frame_peek", read=4)
            self.api.win(self.api.PeekNamedPipe(self.pipe.value, None, 0, None, ctypes.byref(available), None),
                         "startup frame peek")
            if available.value == 0:
                self.check_time(deadline)
                time.sleep(min(self.interval_ns, max(0, deadline - self.sdk.moment_ns())) / 1_000_000_000)
                continue
            width_now = min(width - len(data), available.value)
            part = self.api.read(self.pipe, width_now)
            require(len(part) == width_now, "STARTUP_TRANSPORT_SHORT_READ")
            data.extend(part)
        return bytes(data)

    def step(self, op, action, deadline, value=None):
        require(not self.uncertain and self.index < len(self.steps) and self.steps[self.index] == (op, action),
                "STARTUP_TRANSPORT_STEP")
        self.uncertain = True
        self.check_time(deadline)
        self.verify_link()
        if op == "send":
            require(startup_value(self.registration, action, value), "STARTUP_TRANSPORT_VALUE")
            body = self.sdk.bounded_canonical({"action": action, "value": value}, FRAME_CAP)
            self.check_time(deadline)
            self.api.write(self.pipe, len(body).to_bytes(4, "little") + body)
        else:
            self.polls_left = self.maximum_polls
            size = int.from_bytes(self.read_exact(4, deadline), "little")
            require(0 < size <= FRAME_CAP, "STARTUP_TRANSPORT_FRAME_CAP")
            raw = self.read_exact(size, deadline)
            frame = json.loads(raw)
            require(type(frame) is dict and set(frame) == {"action", "value"} and frame["action"] == action
                    and startup_value(self.registration, action, frame["value"])
                    and self.sdk.bounded_canonical(frame, FRAME_CAP) == raw, "STARTUP_TRANSPORT_FRAME")
            value = frame["value"]
        self.verify_link()
        self.check_time(deadline)
        self.index += 1
        self.uncertain = False
        return value
