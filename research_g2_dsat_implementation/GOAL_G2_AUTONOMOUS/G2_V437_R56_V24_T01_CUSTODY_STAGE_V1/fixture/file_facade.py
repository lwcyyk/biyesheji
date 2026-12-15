"""Candidate R56 file operations retaining unresolved native-return frames."""
from r56_descriptor import descriptor_owner_control


class DirectFileError(RuntimeError):
    def __init__(self, reason, record=None):
        super().__init__(reason)
        self.reason, self.record = reason, record


class FileFacade:
    def __init__(self, backend, budget):
        self.backend, self.budget = backend, budget
        self.pending, self.completed = [], {}

    def _call(self, op, args):
        frame = self.backend.Frame()
        record = {"opcode": op, "state": "CALL_DISPATCHING", "frame": frame}
        self.pending.append(record)
        self.backend.invoke(frame, op, args)
        saved = frame.snapshot()
        record["saved"] = saved
        if saved["stage"] != 2:
            raise DirectFileError("FILE_CALL_UNKNOWN", saved)
        record["state"] = "RETURNED"
        return saved, record

    def _finish(self, record):
        if record["state"] != "RETURNED":
            raise DirectFileError("FILE_ACK_STATE_UNKNOWN")
        record["state"] = "ACK_DISPATCHING"
        record["frame"].ack()
        record["state"] = "ACKNOWLEDGED"
        op = record["opcode"]
        self.completed[op] = self.completed.get(op, 0) + 1
        for index, row in enumerate(self.pending):
            if row is record:
                del self.pending[index]
                return
        raise DirectFileError("FILE_PENDING_RECORD_MISSING")

    def _info(self, handle, kind, width, operation):
        raw = bytearray(width)
        self.budget.charge(operation, read=width)
        saved, record = self._call(25, (handle, kind, raw, width))
        if not saved["raw_return"]:
            raise DirectFileError("FILE_INFORMATION", saved)
        self._finish(record)
        return raw

    def _id_and_standard(self, handle, *, end=False):
        serial = self._info(handle, 18, 24, "source_end_file_id" if end else "file_identity")
        standard = self._info(handle, 1, 24, "source_end_file_standard" if end else "file_standard")
        identity = f"{int.from_bytes(serial[:8], 'little'):016x}" + serial[8:].hex()
        length = int.from_bytes(standard[8:16], "little", signed=True)
        links = int.from_bytes(standard[16:20], "little")
        return identity, length, links, bool(standard[20]), bool(standard[21])

    def identity(self, handle, path, *, directory=False, require_unique_link=True):
        identity, length, links, pending_delete, is_directory = self._id_and_standard(handle)
        tag = self._info(handle, 9, 8, "file_attributes")
        expected = "\\\\?\\" + str(path)
        capacity = (512 if len(expected) > 511 else
                    min(512, len(expected.encode("utf-16-le", "surrogatepass")) // 2 + 1))
        self.budget.charge("file_final_path", read=capacity * 2)
        resolved = bytearray(capacity * 2)
        saved, record = self._call(26, (handle, resolved, capacity, 0))
        count = saved["raw_return"]
        if capacity < 512 and count >= capacity:
            self._finish(record)
            self.budget.charge("file_final_path_fallback", read=1024)
            capacity = 512
            resolved = bytearray(1024)
            saved, record = self._call(26, (handle, resolved, capacity, 0))
            count = saved["raw_return"]
        if not 0 < count < capacity:
            raise DirectFileError("FILE_FINAL_PATH", saved)
        actual = bytes(resolved[:count * 2]).decode("utf-16-le")
        if actual.casefold() != expected.casefold():
            raise DirectFileError("FILE_FINAL_PATH_MISMATCH", saved)
        if (int.from_bytes(tag[:4], "little") & 0x400 or is_directory is not directory or
                pending_delete or (not directory and require_unique_link and links != 1) or length < 0):
            raise DirectFileError("FILE_OBJECT_SHAPE", saved)
        result = {"identity": identity, "bytes": length, "directory": directory}
        self._finish(record)
        return result

    def enumerate_directory(self, handle, max_calls=4):
        if type(max_calls) is not int or not 1 <= max_calls <= 4:
            raise DirectFileError("DIRECTORY_ENUM_CALL_LIMIT")
        entries, seen = [], set()
        for index in range(max_calls):
            raw = bytearray(1024)
            self.budget.charge("directory_enum_batch", read=1024)
            saved, record = self._call(25, (handle, 11 if index == 0 else 10, raw, 1024))
            if not saved["raw_return"]:
                if saved["last_error"] == 18:
                    self._finish(record)
                    return entries
                raise DirectFileError("DIRECTORY_ENUM_FAILED", saved)
            position = 0
            for _ in range(16):
                if position + 104 > len(raw):
                    raise DirectFileError("DIRECTORY_ENUM_HEADER", saved)
                offset = int.from_bytes(raw[position:position + 4], "little")
                width = int.from_bytes(raw[position + 60:position + 64], "little")
                if width % 2 or position + 104 + width > len(raw):
                    raise DirectFileError("DIRECTORY_ENUM_NAME_BOUNDS", saved)
                name = bytes(raw[position + 104:position + 104 + width]).decode("utf-16-le", "surrogatepass")
                if not name or "\x00" in name:
                    raise DirectFileError("DIRECTORY_ENUM_NAME", saved)
                if name not in (".", ".."):
                    if name in seen:
                        raise DirectFileError("DIRECTORY_ENUM_DUPLICATE", saved)
                    seen.add(name)
                    entries.append(name)
                if offset == 0:
                    break
                if offset % 8 or offset < 104 + width or position + offset >= len(raw):
                    raise DirectFileError("DIRECTORY_ENUM_OFFSET", saved)
                position += offset
            else:
                raise DirectFileError("DIRECTORY_ENUM_CHAIN_LIMIT", saved)
            self._finish(record)
        raise DirectFileError("DIRECTORY_ENUM_INCOMPLETE")

    def source_end_identity(self, handle, original):
        identity, length, _, pending_delete, directory = self._id_and_standard(handle, end=True)
        if identity != original["identity"] or length != original["bytes"] or pending_delete or directory:
            raise DirectFileError("PINNED_SOURCE_CHANGED")

    def read(self, handle, maximum, *, tail=False):
        if type(maximum) is not int or not 0 < maximum <= 1024 * 1024:
            raise DirectFileError("FILE_READ_REQUEST")
        raw, count = bytearray(maximum), bytearray(4)
        self.budget.charge("ReadFile", read=maximum, tail=tail)
        saved, record = self._call(22, (handle, raw, maximum, count, None))
        if not saved["raw_return"] and saved["last_error"] == 109:
            self._finish(record)
            return b""
        if not saved["raw_return"]:
            raise DirectFileError("FILE_READ_FAILED", saved)
        transferred = int.from_bytes(count, "little")
        if transferred > maximum or transferred != saved["raw_transferred"]:
            raise DirectFileError("FILE_READ_WIDTH", saved)
        result = bytes(raw[:transferred])
        self._finish(record)
        return result

    def write(self, handle, raw, *, tail=False):
        if type(raw) is not bytes or not 0 < len(raw) <= 8192:
            raise DirectFileError("FILE_WRITE_REQUEST")
        count = bytearray(4)
        self.budget.charge("WriteFile", write=len(raw), tail=tail)
        saved, record = self._call(23, (handle, raw, len(raw), count, None))
        if (not saved["raw_return"] or saved["raw_transferred"] != len(raw) or
                int.from_bytes(count, "little") != len(raw)):
            raise DirectFileError("FILE_WRITE_EFFECT_UNKNOWN", saved)
        self._finish(record)

    def flush(self, handle, *, tail=False):
        self.budget.charge("FlushFileBuffers", tail=tail)
        saved, record = self._call(43, (handle,))
        if not saved["raw_return"]:
            raise DirectFileError("FILE_FLUSH_UNKNOWN", saved)
        self._finish(record)

    def descriptor(self, handle):
        raw, used = bytearray(4096), bytearray(4)
        self.budget.charge("descriptor_owner_control_sid_and_release", read=4096, calls=5)
        saved, record = self._call(27, (handle, 7, raw, 4096, used))
        length = int.from_bytes(used, "little")
        if not saved["raw_return"] or not 20 <= length <= 4096 or length != saved["raw_transferred"]:
            raise DirectFileError("FILE_DESCRIPTOR_UNKNOWN", saved)
        result = descriptor_owner_control(bytes(raw[:length]))
        self._finish(record)
        return result

    def allowed_mask(self, handle, raw_descriptor, token):
        self.budget.charge("descriptor_stability_recheck", read=4096)
        self.budget.charge("AccessCheck_maximum", read=1024)
        saved, record = self._call(46, (handle, token, raw_descriptor))
        if saved["descriptor_match"] != 1 or saved["access_reason"] != 4 or not saved["raw_return"]:
            raise DirectFileError("FILE_ACCESS_CHECK_UNKNOWN", saved)
        result = int(saved["access_granted"]) if saved["access_status"] else 0
        self._finish(record)
        return result
