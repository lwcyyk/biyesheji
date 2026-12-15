"""Candidate direct R56 file/metadata SDK; external loader owns provenance."""
import _sha2
import threading
from file_facade import FileFacade
from process_facade import ProcessFacade

OWNER_SID = "S-1-5-21-3999791725-3004789629-844009965-1001"
TRUSTED_INSTALLER_SID = "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"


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
        with self.api.budget._lock:
            with self.api.lock:
                return self._close_locked(tail=tail)

    def _close_locked(self, *, tail=False):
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
        self.remote_attempts = set()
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

    def _owned_native(self, op, args, name):
        frame = self.backend.Frame()
        record = {"operation": name, "state": "CALL_DISPATCHING", "frame": frame}
        self.records.append(record)
        self.backend.invoke(frame, op, args)
        saved = frame.snapshot()
        record["saved"] = saved
        if saved["stage"] != 2 or saved["effect"] != 2 or saved["handle0"] in (0, (1 << 64) - 1):
            record["state"] = "RETURN_UNKNOWN"
            raise DirectSDKError("DIRECT_OWNED_RETURN_UNKNOWN", saved)
        record["state"] = "ADOPTING"
        return OwnedHandle(self, saved["handle0"], name, record)

    def open_process(self, access, pid, *, operation):
        self.budget.charge(operation)
        return self._owned_native(20, (access, False, pid), operation)

    def duplicate_local(self, source, access, *, inherit=False):
        with self.budget._lock:
            with self.lock:
                return self._duplicate_local_locked(source, access, inherit=inherit)

    def _duplicate_local_locked(self, source, access, *, inherit=False):
        if access != 0x120089 or source.closed or self.owned.get(source.value) is not source:
            raise DirectSDKError("LOCAL_DUPLICATE_SCOPE")
        output = bytearray(8)
        self.budget.charge("DuplicateHandle_readonly_digest")
        owned = self._owned_native(21, ((1 << 64) - 1, source.value, (1 << 64) - 1,
                                       output, access, inherit, 0), "direct_local_duplicate")
        if int.from_bytes(output, "little") != owned.value:
            raise DirectSDKError("DIRECT_DUPLICATE_SLOT_MISMATCH")
        return owned

    def duplicate_remote(self, source, target_process, access):
        """Issue one remote duplicate; independent recipient proof stays required."""
        with self.budget._lock:
            with self.lock:
                return self._duplicate_remote_locked(source, target_process, access)

    def _duplicate_remote_locked(self, source, target_process, access):
        if (access != 0x120081 or source.closed or target_process.closed or
                self.owned.get(source.value) is not source or
                self.owned.get(target_process.value) is not target_process or
                target_process.value in (0, (1 << 64) - 1)):
            raise DirectSDKError("REMOTE_DUPLICATE_SCOPE")
        output = bytearray(8)
        self.budget.charge("DuplicateHandle_directory_to_ROOT")
        with self.lock:
            key = (source.value, target_process.value)
            if key in self.remote_attempts:
                raise DirectSDKError("REMOTE_DUPLICATE_NO_RETRY")
            self.remote_attempts.add(key)
        frame = self.backend.Frame()
        record = {"operation": "DuplicateHandle_remote", "state": "CALL_DISPATCHING",
                  "frame": frame, "target_process": target_process.value}
        self.records.append(record)
        self.backend.invoke(frame, 21, ((1 << 64) - 1, source.value, target_process.value,
                                        output, access, False, 0))
        saved = frame.snapshot()
        record["saved"] = saved
        value = int.from_bytes(output, "little")
        if (saved["stage"] != 2 or not saved["raw_return"] or saved["effect"] != 3 or
                value in (0, (1 << 64) - 1) or saved["handle0"] != value):
            record["state"] = "REMOTE_RETURN_UNKNOWN"
            raise DirectSDKError("REMOTE_DUPLICATE_UNKNOWN", saved)
        record["remote_handle"] = value
        record["state"] = "REMOTE_ISSUED_UNCONFIRMED"
        return value, record

    def linked_ordinary_token(self, actor):
        token = actor.get("token") if type(actor) is dict else None
        if type(token) is not dict or token.get("type") != 1 or token.get("elevated") != 1 or token.get("appcontainer"):
            raise DirectSDKError("ELEVATED_ACTOR_REQUIRED")
        self.budget.charge("open_source_primary_token", calls=2)
        primary = self._owned_native(28, ((1 << 64) - 1, 8, bytearray(8)), "direct_source_primary")
        with primary:
            self.budget.charge("linked_ordinary_token", read=8)
            linked = self._owned_native(41, (primary.value,), "direct_linked_primary")
            with linked:
                kind, kind_used = self.process._token_info(linked.value, 8, 4)
                elevation, elevation_used = self.process._token_info(linked.value, 20, 4)
                app, app_used = self.process._token_info(linked.value, 29, 4)
                user, user_used = self.process._token_info(linked.value, 1, 512)
                sid = self.process._sid_at_returned_pointer(user, user_used, nullable=False)
                if ((kind_used, elevation_used, app_used) != (4, 4, 4) or
                    int.from_bytes(kind, "little") != 1 or int.from_bytes(elevation, "little") != 0 or
                    int.from_bytes(app, "little") != 0 or sid != token.get("user_sid")):
                    raise DirectSDKError("LINKED_ORDINARY_TOKEN_MISMATCH")
                self.budget.charge("duplicate_ordinary_identification_token")
                subject = self._owned_native(42, (linked.value,), "direct_ordinary_identification")
                try:
                    stats, used = self.process._token_info(subject.value, 10, 56)
                    if (used != 56 or int.from_bytes(stats[24:28], "little") != 2 or
                            int.from_bytes(stats[28:32], "little") != 1):
                        raise DirectSDKError("IDENTIFICATION_TOKEN_MISMATCH")
                    return subject
                except BaseException:
                    try:
                        subject.close(tail=True)
                    except BaseException:
                        pass
                    raise

    def pipe(self, *, child_reads):
        """Create and register both ends before releasing the native frame."""
        with self.budget._lock:
            with self.lock:
                self.budget.charge("CreatePipe")
                reader_out, writer_out, attributes = bytearray(8), bytearray(8), bytearray(24)
                attributes[:4] = (24).to_bytes(4, "little")
                attributes[16:20] = (1).to_bytes(4, "little")
                frame = self.backend.Frame()
                record = {"operation": "CreatePipe", "state": "CALL_DISPATCHING", "frame": frame}
                self.records.append(record)
                reader = writer = None
                try:
                    self.backend.invoke(frame, 3, (reader_out, writer_out, attributes, 4096))
                    saved = frame.snapshot()
                    record["saved"] = saved
                    if (saved["stage"] != 2 or saved["effect"] != 2 or saved["handle_count"] != 2 or
                        int.from_bytes(reader_out, "little") != saved["handle0"] or
                        int.from_bytes(writer_out, "little") != saved["handle1"]):
                        record["state"] = "PIPE_RETURN_UNKNOWN"
                        raise DirectSDKError("PIPE_RETURN_UNKNOWN", saved)
                    record["state"] = "ADOPTING_PAIR"
                    reader = OwnedHandle(self, saved["handle0"], "pipe_read")
                    writer = OwnedHandle(self, saved["handle1"], "pipe_write")
                    record["owners"] = (reader, writer)
                    record["state"] = "ACK_PENDING"
                    frame.ack()
                    record["state"] = "OWNED_PAIR"
                    parent = writer if child_reads else reader
                    self.budget.charge("pipe_parent_not_inherited")
                    flag_frame = self.backend.Frame()
                    flag_record = {"operation": "SetHandleInformation", "state": "CALL_DISPATCHING",
                                   "frame": flag_frame}
                    self.records.append(flag_record)
                    self.backend.invoke(flag_frame, 4, (parent.value, 1, 0))
                    flag_saved = flag_frame.snapshot()
                    flag_record["saved"] = flag_saved
                    if flag_saved["stage"] != 2 or not flag_saved["raw_return"]:
                        flag_record["state"] = "RETURN_UNKNOWN"
                        raise DirectSDKError("PIPE_INHERITANCE_UNKNOWN", flag_saved)
                    flag_record["state"] = "ACK_PENDING"
                    flag_frame.ack()
                    flag_record["state"] = "ACKNOWLEDGED"
                    return reader, writer
                except BaseException:
                    for handle in (reader, writer):
                        if handle is not None and not handle.closed and not handle.close_attempted:
                            try:
                                handle.close(tail=True)
                            except BaseException:
                                pass
                    raise

    def local_resolution(self, exports):
        """Check local closure; remote reports still require ROOT confirmation."""
        with self.budget._lock:
            with self.lock:
                if self.owned or self.budget.live_handles or self.budget.retained:
                    raise DirectSDKError("DIRECT_LOCAL_HANDLE_UNKNOWN")
                if self.files.pending or any(row["state"] not in ("ACKNOWLEDGED", "CLOSED")
                                             for row in self.process.pending):
                    raise DirectSDKError("DIRECT_NATIVE_FRAME_UNKNOWN")
                remote = []
                for row in self.records:
                    state = row["state"]
                    if state in ("CLOSED", "ACKNOWLEDGED"):
                        continue
                    if state == "OWNED" and row["owned"].closed:
                        continue
                    if state == "OWNED_PAIR" and all(item.closed for item in row["owners"]):
                        continue
                    if state == "REMOTE_ISSUED_UNCONFIRMED":
                        remote.append(row["remote_handle"])
                        continue
                    raise DirectSDKError("DIRECT_LOCAL_RETURN_UNKNOWN")
                if (type(exports) not in (list, tuple) or len(remote) != len(self.remote_attempts) or
                        len(remote) != len(exports) or len(set(remote)) != len(remote) or
                        sorted(remote) != sorted(row["handle"] for row in exports)):
                    raise DirectSDKError("DIRECT_REMOTE_REPORT_UNKNOWN")
                return {"local": "RELEASED", "remote": "ROOT_CONFIRMATION_PENDING" if remote else "NONE",
                        "remote_count": len(remote)}

    def seek_zero(self, handle):
        self.budget.charge("SetFilePointerEx_shared_digest_zero")
        saved, record = self.files._call(44, (handle.value,))
        if not saved["raw_return"]:
            raise DirectSDKError("DIRECT_SEEK_UNKNOWN", saved)
        self.files._finish(record)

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
