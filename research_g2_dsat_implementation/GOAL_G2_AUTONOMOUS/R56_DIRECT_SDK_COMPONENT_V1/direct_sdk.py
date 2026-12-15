"""Candidate direct R56 file/metadata SDK; external loader owns provenance."""
import _sha2
import threading
from file_facade import FileFacade
from process_facade import ProcessFacade


class DirectSDKError(RuntimeError):
    def __init__(self, reason, record=None):
        super().__init__(reason)
        self.reason, self.record = reason, record


class OwnedHandle:
    def __init__(self, api, value, name, record=None):
        if type(value) is not int or value in (0, (1 << 64) - 1):
            raise DirectSDKError("DIRECT_HANDLE_REQUIRED")
        self.api, self.value, self.name = api, value, name
        self.closed, self.close_attempted = False, False
        try:
            api.budget.hold()
        except BaseException:
            with api.budget._lock:
                api.budget.live_handles += 1
                api.budget.peak_handles = max(api.budget.peak_handles, api.budget.live_handles)
                api.budget.retained.append(self)
            if record is not None:
                record["state"] = "ADOPTION_UNKNOWN"
            raise
        with api.lock:
            if value in api.owned:
                if record is not None:
                    record["state"] = "ADOPTION_UNKNOWN"
                raise DirectSDKError("DUPLICATE_LIVE_HANDLE")
            api.owned[value] = self
            if record is not None:
                record["owned"] = self
                record["state"] = "ACK_PENDING"
                record["frame"].ack()
                record["state"] = "OWNED"

    def close(self, *, tail=False):
        if self.closed:
            return
        if self.close_attempted:
            raise DirectSDKError("HANDLE_CLOSE_NO_RETRY")
        self.close_attempted = True
        self.api.budget.charge("CloseHandle:" + self.name, tail=tail)
        frame = self.api.backend.Frame()
        record = {"operation": "CloseHandle", "state": "CALL_DISPATCHING", "frame": frame, "handle": self.value}
        self.api.records.append(record)
        self.api.backend.invoke(frame, 19, (self.value,))
        saved = frame.snapshot()
        record["saved"] = saved
        if saved["stage"] != 2 or not saved["raw_return"]:
            record["state"] = "CLOSE_UNKNOWN"
            self.api.budget.retained.append(self)
            raise DirectSDKError("HANDLE_CLOSE_UNKNOWN", saved)
        record["state"] = "ACCOUNTING"
        frame.ack()
        self.api.budget.released()
        self.closed = True
        with self.api.lock:
            self.api.owned.pop(self.value)
        record["state"] = "CLOSED"

    def __enter__(self):
        return self

    def __exit__(self, kind, value, traceback):
        if kind is None:
            self.close()
        else:
            try:
                self.close(tail=True)
            except BaseException:
                pass
        return False


class Win32:
    """Read-oriented facade; creation and remote transfer remain separate."""
    def __init__(self, budget, backend):
        self.budget, self.backend = budget, backend
        self.lock, self.owned, self.records = threading.RLock(), {}, []
        self.files = FileFacade(backend, budget)
        self.process = ProcessFacade(backend, budget)

    def open(self, path, access, *, directory=False, share=1, create=False, sddl=None, inherit=False):
        if create or sddl is not None or inherit:
            raise DirectSDKError("DIRECT_OPEN_EXISTING_ONLY")
        self.budget.charge("CreateFileW")
        frame = self.backend.Frame()
        record = {"operation": "CreateFileW", "state": "CALL_DISPATCHING", "frame": frame}
        self.records.append(record)
        flags = 0x00200000 | (0x02000000 if directory else 0)
        self.backend.invoke(frame, 24, (str(path), access, share, None, 3, flags, None))
        saved = frame.snapshot()
        record["saved"] = saved
        if saved["stage"] != 2 or saved["effect"] != 2:
            record["state"] = "OPEN_UNKNOWN"
            raise DirectSDKError("DIRECT_OPEN_UNKNOWN", saved)
        record["state"] = "ADOPTING"
        return OwnedHandle(self, saved["handle0"], str(path), record)

    def identity(self, handle, path, *, directory=False, require_unique_link=True):
        return self.files.identity(handle.value, path, directory=directory, require_unique_link=require_unique_link)

    def source_end_identity(self, handle, original):
        return self.files.source_end_identity(handle.value, original)

    def read(self, handle, maximum, *, tail=False):
        return self.files.read(handle.value, maximum, tail=tail)

    def write(self, handle, raw, *, tail=False):
        return self.files.write(handle.value, raw, tail=tail)

    def flush(self, handle, *, tail=False):
        return self.files.flush(handle.value, tail=tail)

    def descriptor(self, handle):
        return self.files.descriptor(handle.value)

    def allowed_mask(self, handle, raw_descriptor, token):
        return self.files.allowed_mask(handle.value, raw_descriptor, token.value)

    def fingerprint(self, handle, *, expected_pid=None):
        return self.process.fingerprint(handle.value, expected_pid=expected_pid)

    def token(self, handle):
        return self.process.token(handle.value)

    def sync_directory(self, path):
        with self.open(path, 0x40020080, directory=True, share=3) as directory:
            self.identity(directory, path, directory=True)
            self.flush(directory)

    def file_bytes(self, path, maximum, *, expected_id=None):
        with self.open(path, 0x80020080, share=1) as handle:
            facts = self.identity(handle, path)
            if not 0 <= facts["bytes"] <= maximum or (expected_id is not None and facts["identity"] != expected_id):
                raise DirectSDKError("DIRECT_FILE_READ_SCOPE")
            parts, remaining = [], facts["bytes"]
            while remaining:
                requested = min(65536, remaining)
                part = self.read(handle, requested)
                if len(part) != requested:
                    raise DirectSDKError("DIRECT_FILE_SHORT_READ")
                parts.append(part)
                remaining -= requested
            if self.read(handle, 1) != b"" or self.identity(handle, path) != facts:
                raise DirectSDKError("DIRECT_FILE_CHANGED")
        return facts, b"".join(parts)


def hash_and_pin(api, path, expected=None, *, require_unique_link=True):
    handle = api.open(path, 0x80020080, share=1)
    try:
        before = api.identity(handle, path, require_unique_link=require_unique_link)
        checksum, left = _sha2.sha256(), before["bytes"]
        while left:
            count = min(left, 65536)
            part = api.read(handle, count)
            if len(part) != count:
                raise DirectSDKError("DIRECT_SOURCE_SHORT_READ")
            checksum.update(part)
            left -= count
        if api.read(handle, 1) != b"":
            raise DirectSDKError("DIRECT_SOURCE_CHANGED")
        api.source_end_identity(handle, before)
        digest = checksum.hexdigest()
        if expected is not None and digest != expected:
            raise DirectSDKError("DIRECT_SOURCE_PIN_DIGEST")
        return handle, {"path": str(path), "identity": before["identity"],
                        "bytes": before["bytes"], "sha256": digest}
    except BaseException:
        try:
            handle.close(tail=True)
        except BaseException:
            pass
        raise
