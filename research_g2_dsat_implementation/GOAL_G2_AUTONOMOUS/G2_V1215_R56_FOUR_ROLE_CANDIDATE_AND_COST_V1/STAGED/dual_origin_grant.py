"""Resolve one startup offer and grant on two separately bound read lanes."""

from hashlib import sha256
import json
import time


OFFER_CAP = 16384
GRANT_CAP = 4096
PIPE_READ_ACCESS = 0x120089
PROCESS_QUERY_WAIT = 0x101000


def need(value, issue):
    if not value:
        raise ValueError(issue)


def fixed_hex(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def identity_shape(row):
    return (type(row) is dict and set(row) == {"pid", "created"} and type(row["pid"]) is int
            and 0 < row["pid"] < 2**32 and type(row["created"]) is str and 0 < len(row["created"]) <= 20
            and row["created"].isascii() and row["created"].isdecimal()
            and row["created"] == str(int(row["created"])) and 0 < int(row["created"]) < 2**64)


class GrantReader:
    """Borrow the watched originals and read endpoints from the qualified outer entry."""

    def __init__(self, backend, read_pipe, reserve, *, offer_reader, grant_reader,
                 parent_original, issuer_original, parent_birth, issuer_birth, role, attempt,
                 maximum_polls, deadline):
        supplied = (offer_reader, grant_reader, parent_original, issuer_original)
        need(all(type(value) is int and 0 < value < 2**64 for value in supplied) and len(set(supplied)) == 4,
             "R56_GRANT_BORROWED_DISTINCT_HANDLES")
        need(identity_shape(parent_birth) and identity_shape(issuer_birth) and parent_birth["pid"] != issuer_birth["pid"],
             "R56_GRANT_DISTINCT_SENDER_BIRTHS")
        need(role in ("H", "L", "W") and fixed_hex(attempt) and type(maximum_polls) is int
             and 0 < maximum_polls <= 512 and time.monotonic() < deadline, "R56_GRANT_SCOPE")
        self.backend, self.read_pipe, self.reserve = backend, read_pipe, reserve
        self.offer_reader, self.grant_reader = offer_reader, grant_reader
        self.parent_original, self.issuer_original = parent_original, issuer_original
        self.parent_birth, self.issuer_birth = parent_birth.copy(), issuer_birth.copy()
        self.role, self.attempt = role, attempt
        self.deadline, self.polls_left = deadline, maximum_polls
        self.ops = {name: n for n, name in enumerate(backend.API_NAMES)}
        need(self.ops.get("NtQueryObjectBasic56") == 45 and self.ops.get("GetNamedPipeServerProcessId") == 53
             and self.ops.get("GetCurrentParentProcessId") == 55,
             "R56_GRANT_FIXED_ABI")
        self.state = "CREATED"
        self.data_requested = 0
        self.final_release_state = "CREATED"

    def charge(self, name, width):
        need(time.monotonic() < self.deadline and self.reserve(name, width) is True, "R56_GRANT_READ_ADMISSION")

    def call(self, name, *args, read=0):
        self.charge(name, read)
        native = self.backend.Frame()
        opcode = self.ops[name]
        self.backend.invoke(native, opcode, args)
        observed = native.snapshot()
        need(observed["stage"] == 2 and observed["opcode"] == opcode, "R56_GRANT_NATIVE_RETURN_UNKNOWN")
        if opcode == 45:
            need(observed["return_kind"] == 4 and observed["raw_transferred"] == 56, "R56_GRANT_ACCESS_ABI_WIDTH")
        if opcode == 55:
            need(observed["return_kind"] == 3 and observed["raw_transferred"] == 48,
                 "R56_GRANT_DIRECT_PARENT_ABI_WIDTH")
        native.ack()
        return observed["raw_return"]

    def access(self, handle):
        value = bytearray(56)
        need(self.call("NtQueryObjectBasic56", handle, value, read=56) == 0, "R56_GRANT_ACCESS_QUERY")
        return int.from_bytes(value[4:8], "little")

    def birth(self, original):
        times = [bytearray(8) for _ in range(4)]
        pid = self.call("GetProcessId", original, read=4)
        need(pid > 0 and self.call("GetProcessTimes", original, *times, read=32) == 1
             and not any(times[1]) and self.call("WaitForSingleObject", original, 0) == 258, "R56_GRANT_PROCESS_LIVE")
        return {"pid": pid, "created": str(int.from_bytes(times[0], "little"))}

    def verify_direct_parent(self):
        parent = self.call("GetCurrentParentProcessId", read=52)
        need(type(parent) is int and 0 < parent < 2**32, "R56_GRANT_DIRECT_PARENT_QUERY")
        need(parent == self.parent_birth["pid"], "R56_GRANT_DIRECT_PARENT_REQUIRED")

    def verify_endpoint(self, reader, original, expected):
        need(self.call("GetFileType", reader) == 3 and self.access(reader) == PIPE_READ_ACCESS
             and self.access(original) == PROCESS_QUERY_WAIT, "R56_GRANT_ENDPOINT_RIGHTS")
        peer = bytearray(4)
        need(self.call("GetNamedPipeServerProcessId", reader, peer, read=4) == 1
             and int.from_bytes(peer, "little") == expected["pid"], "R56_GRANT_WRONG_PIPE_SERVER")
        need(self.birth(original) == expected, "R56_GRANT_SENDER_BIRTH_CHANGED")

    def exact(self, handle, width):
        data = bytearray()
        while len(data) < width:
            need(self.polls_left > 0, "R56_GRANT_POLL_CAP")
            self.polls_left -= 1
            available = bytearray(4)
            need(self.call("PeekNamedPipe", handle, None, 0, None, available, None, read=4) == 1, "R56_GRANT_FRAME_PEEK")
            n = min(width - len(data), int.from_bytes(available, "little"))
            if n == 0:
                time.sleep(min(0.01, max(0, self.deadline - time.monotonic())))
                continue
            self.charge("grant.ReadFile", n)
            self.data_requested += n
            piece, status = self.read_pipe(handle, n)
            need(status == 0 and len(piece) == n, "R56_GRANT_FRAME_SHORT")
            data.extend(piece)
        return bytes(data)

    def receive_final_release(self, reply_reader, width):
        """Read once on the lease reply endpoint supplied by the qualified caller."""
        need(self.state == "AUTHENTICATED_OFFER_BYTES_READY" and
             self.final_release_state == "CREATED", "R56_FINAL_RELEASE_ALREADY_SPENT_OR_UNBOUND")
        self.final_release_state = "UNKNOWN_NO_RETRY"
        originals = (self.offer_reader, self.grant_reader, self.parent_original, self.issuer_original)
        need(width == 12 and type(reply_reader) is int and 0 < reply_reader < 2**64 and
             reply_reader not in originals, "R56_FINAL_RELEASE_READER_SCOPE")
        self.verify_endpoint(reply_reader, self.issuer_original, self.issuer_birth)
        terminal = self.exact(reply_reader, width)
        self.verify_endpoint(reply_reader, self.issuer_original, self.issuer_birth)
        self.final_release_state = "ISSUER_FINAL_RELEASE_BYTES_READY"
        return terminal

    def frame(self, handle, cap):
        width = int.from_bytes(self.exact(handle, 4), "little")
        need(0 < width <= cap, "R56_GRANT_FRAME_WIDTH")
        return self.exact(handle, width)

    def resolve(self):
        need(self.state == "CREATED", "R56_GRANT_ALREADY_SPENT")
        self.state = "UNKNOWN_NO_RETRY"
        self_handle = self.call("GetCurrentProcess")
        recipient = self.birth(self_handle)
        self.verify_direct_parent()
        self.verify_endpoint(self.offer_reader, self.parent_original, self.parent_birth)
        self.verify_endpoint(self.grant_reader, self.issuer_original, self.issuer_birth)
        frame = self.frame(self.grant_reader, GRANT_CAP)
        grant = json.loads(frame)
        need(type(grant) is dict and set(grant) == {"state", "role", "attempt", "recipient", "offer_sha256"}
             and json.dumps(grant, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("ascii") == frame
             and grant["state"] == "R56_DESCENDANT_GRANT_BOUND" and grant["role"] == self.role
             and identity_shape(grant["recipient"]) and grant["attempt"] == self.attempt and grant["recipient"] == recipient
             and fixed_hex(grant["offer_sha256"]), "R56_GRANT_BINDING")
        offer = self.frame(self.offer_reader, OFFER_CAP)
        need(sha256(offer).hexdigest() == grant["offer_sha256"], "R56_GRANT_OFFER_DIGEST")
        self.verify_endpoint(self.offer_reader, self.parent_original, self.parent_birth)
        self.verify_endpoint(self.grant_reader, self.issuer_original, self.issuer_birth)
        need(self.birth(self_handle) == recipient, "R56_GRANT_RECIPIENT_CHANGED")
        self.state = "AUTHENTICATED_OFFER_BYTES_READY"
        return offer, grant["offer_sha256"]
