"""Use the caller's clock and keep custody of a failed archive read."""

from hashlib import sha256


class BoundArchiveReadback:
    def __init__(self, counter, reader_factory, exact_read, outer_start, work_due, hard_due, seal_first):
        if not 0 < outer_start < work_due < hard_due:
            raise ValueError("R47_ARCHIVE_OUTER_CLOCK")
        self.counter = counter
        self.reader_factory = reader_factory
        self.exact_read = exact_read
        self.outer_start = outer_start
        self.work_due = work_due
        self.hard_due = hard_due
        self.seal_first = seal_first
        self.open_attempts = 0
        self.original = None
        self.close_issued = False
        self.used = False

    def run(self, slots, tail_wait):
        if self.used:
            raise ValueError("R47_ARCHIVE_READBACK_ALREADY_ATTEMPTED")
        self.used = True
        results = {}
        for leaf, expected in slots.items():
            if self.counter() >= self.work_due:
                return self.stop(leaf, "R47_ARCHIVE_OUTER_WORK_CUTOFF", results, tail_wait)
            try:
                self.open_attempts += 1
                reader = self.reader_factory(leaf, expected)
                self.original = reader
                self.close_issued = False
                size = expected["bytes"]
                raw = self.exact_read(reader, 0, size, self.work_due) if size else b""
                if len(raw) != size or sha256(raw).hexdigest() != expected["sha256"]:
                    raise ValueError("R47_ARCHIVE_READ_DIGEST")
                if self.exact_read(reader, size, 1, self.work_due):
                    raise ValueError("R47_ARCHIVE_READ_EOF")
                self.close_issued = True
                closed = reader.close()
                self.original = None
            except (OSError, AssertionError, ValueError) as error:
                return self.stop(leaf, str(error)[:192] or type(error).__name__, results, tail_wait)
            if closed >= self.work_due:
                return self.stop(leaf, "R47_ARCHIVE_OUTER_CLOSE_CUTOFF", results, tail_wait)
            results[leaf] = {**expected, "eof": True, "closed_qpc": closed, "requests": reader.requests}
        return {**self.window(), "state": "PASS_BOUND_ARCHIVE_READBACK", "files": results}

    def window(self):
        return {"outer_start_qpc": self.outer_start, "work_due_qpc": self.work_due,
                "hard_due_qpc": self.hard_due, "open_attempts": self.open_attempts}

    def stop(self, leaf, issue, completed, tail_wait):
        reader = self.original
        pending = reader.pending if reader is not None else None
        first = {**self.window(), "state": "UNKNOWN_NO_RETRY", "leaf": leaf, "issue": issue,
                 "observed_qpc": self.counter(), "pending_offset": pending.offset if pending else None,
                 "pending_submitted_qpc": pending.submitted_qpc if pending else None,
                 "requests": [item.copy() for item in reader.requests] if reader is not None else []}
        first_reference = self.seal_first(first)
        tail = None
        if reader is not None and not self.close_issued:
            tail = self.finish_existing(reader, pending, tail_wait)
        return {**self.window(), "state": first["state"], "files": completed, "first": first_reference,
                "tail": tail, "original_retained": self.original is not None}

    def finish_existing(self, reader, pending, tail_wait):
        receipt = {"same_pending_operation": False, "eof": False, "closed_qpc": None}
        if self.counter() >= self.hard_due:
            return receipt
        try:
            if pending is not None:
                reader.wait_at_deadline = tail_wait
                result = reader.observe(self.hard_due)
                if result is None or not result[1]:
                    return receipt
                receipt["same_pending_operation"] = True
                raw = result[0]
                size = reader.expected["bytes"]
                if pending.offset == size and pending.width == 1:
                    receipt["eof"] = raw == b""
                elif pending.offset == 0 and len(raw) == size and sha256(raw).hexdigest() == reader.expected["sha256"]:
                    receipt["eof"] = self.exact_read(reader, size, 1, self.hard_due) == b""
            self.close_issued = True
            receipt["closed_qpc"] = reader.close()
            receipt["closed_before_hard_due"] = receipt["closed_qpc"] < self.hard_due
            self.original = None
        except (OSError, AssertionError, ValueError) as error:
            receipt["issue"] = str(error)[:192] or type(error).__name__
        finally:
            receipt["requests"] = [item.copy() for item in reader.requests]
        return receipt
