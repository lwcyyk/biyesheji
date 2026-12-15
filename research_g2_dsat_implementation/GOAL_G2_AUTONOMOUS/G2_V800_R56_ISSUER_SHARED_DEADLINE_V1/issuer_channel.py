"""Serve one authenticated serial lease window under the owner's deadline."""

from math import isfinite


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


class IssuerChannel:
    """Borrow qualified nonblocking transport and an externally metered issuer.

    The caller keeps the process and source originals through terminal custody.
    Each transport callback must use the deadline for any calls it owns.
    """

    def __init__(self, window, *, deadline, poll_limit, now, pause, reserve, peek, read, finish):
        self.leases = len(window.sources)
        require(0 < self.leases <= 64 and type(poll_limit) is int and poll_limit > 0 and
                type(deadline) in (int, float) and isfinite(deadline) and deadline > 0 and
                all(callable(callback) for callback in (now, pause, reserve, peek, read, finish)),
                "R56_ISSUER_CHANNEL_SCOPE")
        self.window, self.deadline, self.poll_limit = window, deadline, poll_limit
        self.now, self.pause, self.reserve = now, pause, reserve
        self.peek, self.read, self.finish = peek, read, finish
        self.state = "CREATED"
        self.peeks = self.read_calls = self.requested = self.received = 0
        self.release_attempted = self.release_returned = False

    def check_time(self):
        require(self.now() < self.deadline, "R56_ISSUER_SHARED_WORK_DEADLINE")

    def admit(self, operation, width):
        self.check_time()
        require(self.reserve(operation, width) is True, "R56_ISSUER_CHANNEL_RESERVATION")
        self.check_time()

    def request(self):
        raw = bytearray()
        while len(raw) < 5:
            require(self.peeks < self.poll_limit, "R56_ISSUER_TOTAL_POLL_CAP")
            self.admit("PeekNamedPipe", 4)
            self.peeks += 1
            available = self.peek(self.deadline)
            require(type(available) is int and 0 <= available < 2**32, "R56_ISSUER_PEEK_RESULT")
            width = min(available, 5-len(raw))
            if width == 0:
                self.check_time()
                self.pause(min(0.002, max(0, self.deadline-self.now())))
                continue
            self.admit("ReadFile", width)
            self.read_calls += 1
            self.requested += width
            part = self.read(width, self.deadline)
            require(type(part) is bytes and len(part) == width, "R56_ISSUER_REQUEST_SHORT_READ")
            self.received += len(part)
            self.check_time()
            raw.extend(part)
        return bytes(raw)

    def run_once(self):
        require(self.state == "CREATED", "R56_ISSUER_CHANNEL_ALREADY_SPENT")
        self.state = "UNKNOWN_NO_RETRY"
        issue = None
        try:
            started = self.window.observation()
            require(started == {"state": "AWAITING_REQUEST", "completed": 0, "duplicate_calls": 0, "outstanding": None},
                    "R56_ISSUER_CHANNEL_EXISTING_WINDOW")
            for _ in range(2*self.leases):
                frame = self.request()
                self.check_time()
                self.window.handle_request(frame)
                self.check_time()
            final = self.window.observation()
            require(final == {"state": "ALL_LEASES_RELEASED", "completed": self.leases,
                              "duplicate_calls": self.leases, "outstanding": None}, "R56_ISSUER_CHANNEL_FINAL_WINDOW")
            self.admit("FinalReleaseWriteFile", 12)
            self.release_attempted = True
            self.release_returned = self.finish(self.leases.to_bytes(4, "little") + b"CLOSE-OK", self.deadline) is True
            require(self.release_returned, "R56_ISSUER_FINAL_RELEASE_RETURN_UNKNOWN")
            self.check_time()
            self.state = "ALL_LEASES_RELEASED_AND_NOTIFIED"
        except Exception as error:
            tag = str(error) if type(error) is ValueError else type(error).__name__
            issue = tag if tag.isascii() and tag.replace("_", "").isalnum() and len(tag) <= 96 else type(error).__name__
        return {"state": self.state, "issue": issue, "window": self.window.observation(),
                "peeks": self.peeks, "read_calls": self.read_calls, "read_requested": self.requested,
                "read_returned": self.received, "final_release_attempted": self.release_attempted,
                "final_release_returned": self.release_returned}
