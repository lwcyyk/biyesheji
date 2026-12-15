"""Receive Native document references from an already qualified pipe authority."""

import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import time


def require(value, issue):
    if not value:
        raise ValueError(issue)


class AuthorityReferenceChannel:
    """Borrow the qualified pipe and original authority handle from caller custody.

    The caller supplies the actual approved actor, the original handles and
    admitted numeric limits. This class neither opens a process by PID nor
    grants the authority or creates approval documents.
    """

    def __init__(self, sdk, api, pipe, original_authority, authority_birth, *,
                 maximum_request, maximum_response, maximum_polls, interval_ns):
        require(type(maximum_request) is int and 4 < maximum_request <= sdk.MAX_RECORD
                and type(maximum_response) is int and 0 < maximum_response <= 1024 * 1024
                and type(maximum_polls) is int and maximum_polls > 0
                and type(interval_ns) is int and interval_ns > 0, "AUTHORITY_REFERENCE_LIMITS")
        require(type(authority_birth.get("pid")) is int and authority_birth["pid"] > 0
                and type(authority_birth.get("created")) is int and authority_birth["created"] > 0
                and not authority_birth["exited"] and not authority_birth["in_job"],
                "AUTHORITY_REFERENCE_QUALIFIED_BIRTH_REQUIRED")
        self.sdk, self.api, self.pipe = sdk, api, pipe
        self.authority, self.birth = original_authority, authority_birth.copy()
        self.maximum_request = maximum_request
        self.maximum_response = maximum_response
        self.maximum_polls = maximum_polls
        self.interval_ns = interval_ns
        self.phase = "manifest_ref"
        self.sequence = 0
        api.budget.charge("reference_channel_mode_resolve", calls=2)
        kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
        self.pipe_state = kernel.GetNamedPipeHandleStateW
        self.pipe_state.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD),
                                    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                                    ctypes.c_void_p, wintypes.DWORD)
        self.pipe_state.restype = wintypes.BOOL

    def check_time(self, deadline):
        require(self.sdk.moment_ns() < deadline <= self.api.budget.work_until_ns, "AUTHORITY_REFERENCE_DEADLINE")

    def verify_endpoint(self):
        peer = wintypes.DWORD()
        self.api.budget.charge("reference_channel_server_pid", read=4)
        self.api.win(self.api.GetNamedPipeServerProcessId(self.pipe.value, ctypes.byref(peer)), "reference authority peer")
        self.api.budget.charge("reference_channel_original_pid", read=4)
        require(peer.value == self.birth["pid"] == self.api.GetProcessId(self.authority.value),
                "AUTHORITY_REFERENCE_PEER")
        actual = self.api.fingerprint(self.authority, expected_pid=self.birth["pid"])
        require(actual["created"] == self.birth["created"] and not actual["exited"] and not actual["in_job"]
                and Path(actual["image"]) == Path(self.birth["image"]), "AUTHORITY_REFERENCE_ORIGINAL_LIVENESS")
        mode = wintypes.DWORD()
        self.api.budget.charge("reference_channel_byte_nowait_mode", read=4)
        self.api.win(self.pipe_state(self.pipe.value, ctypes.byref(mode), None, None, None, None, 0),
                     "reference channel mode")
        require(mode.value & 3 == 1, "AUTHORITY_REFERENCE_BYTE_NOWAIT_REQUIRED")

    def read_exact(self, width, deadline):
        data = bytearray()
        while len(data) < width:
            self.check_time(deadline)
            require(self.polls_left > 0, "AUTHORITY_REFERENCE_POLL_BOUND")
            self.polls_left -= 1
            available = wintypes.DWORD()
            self.api.budget.charge("reference_channel_peek", read=4)
            self.api.win(self.api.PeekNamedPipe(self.pipe.value, None, 0, None, ctypes.byref(available), None),
                         "reference frame peek")
            if available.value:
                amount = min(width - len(data), available.value)
                require(amount <= self.bytes_left, "AUTHORITY_REFERENCE_REQUESTED_READ_BOUND")
                self.bytes_left -= amount
                part = self.api.read(self.pipe, amount)
                require(0 < len(part) <= amount, "AUTHORITY_REFERENCE_SHORT_OR_EOF")
                data.extend(part)
            else:
                left = deadline - self.sdk.moment_ns()
                require(left > 0, "AUTHORITY_REFERENCE_DEADLINE")
                time.sleep(min(self.interval_ns, left) / 1_000_000_000)
        return bytes(data)

    def exchange(self, action, next_phase, value, deadline):
        require(self.phase == action, "AUTHORITY_REFERENCE_ORDER")
        # Spend the phase before I/O so an uncertain send can never be retried.
        self.phase = None
        self.check_time(deadline)
        self.verify_endpoint()
        request = self.sdk.wire({"sequence": self.sequence + 1, "action": action, "value": value})
        require(len(request) <= self.maximum_request, "AUTHORITY_REFERENCE_REQUEST_BOUND")
        self.check_time(deadline)
        self.api.write(self.pipe, request)
        self.sequence += 1
        self.polls_left = self.maximum_polls
        self.bytes_left = self.maximum_response + 4
        width = int.from_bytes(self.read_exact(4, deadline), "little")
        require(0 < width <= self.maximum_response, "AUTHORITY_REFERENCE_RESPONSE_BOUND")
        raw = self.read_exact(width, deadline)
        envelope = json.loads(raw)
        require(type(envelope) is dict and self.sdk.canonical(envelope) == raw
                and type(envelope.get("sequence")) is int and envelope["sequence"] == self.sequence
                and envelope.get("action") == action and envelope.get("status") == "CONFIRMED"
                and type(envelope.get("value")) is dict, "AUTHORITY_REFERENCE_RESPONSE")
        self.verify_endpoint()
        self.check_time(deadline)
        self.phase = next_phase
        return envelope["value"]

    def manifest_ref(self, issuer_birth, entry_birth, deadline_ns):
        return self.exchange("manifest_ref", "commit_refs", {"issuer": issuer_birth, "entry": entry_birth},
                             deadline_ns)["manifest"]

    def commit_refs(self, manifest_ref, birth_ref, deadline_ns):
        response = self.exchange("commit_refs", "start_decision", {"manifest": manifest_ref, "birth_receipt": birth_ref},
                                 deadline_ns)
        return response["plan"], response["commit"]

    def start_decision(self, native_commit, deadline_ns):
        require(native_commit.get("event") == "COMMIT_OBSERVED"
                and type(native_commit.get("entry_resumes")) is int and native_commit["entry_resumes"] == 0,
                "AUTHORITY_REFERENCE_NATIVE_COMMIT_REQUIRED")
        response = self.exchange("start_decision", None, {"observed_commit": native_commit}, deadline_ns)
        return response["approval"], response["body"]
