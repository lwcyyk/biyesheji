"""Candidate direct Win64 process metadata and token queries for R56."""
from r56_descriptor import owner_sid_text


class DirectProcessError(RuntimeError):
    def __init__(self, reason, record=None):
        super().__init__(reason)
        self.reason, self.record = reason, record


class TokenHold:
    def __init__(self, value):
        self.value = value
        self.closed = False
        self.close_attempted = False


class ProcessFacade:
    def __init__(self, backend, budget):
        self.backend, self.budget = backend, budget
        self.pending = []

    def _call(self, op, args):
        frame = self.backend.Frame()
        record = {"opcode": op, "state": "CALL_DISPATCHING", "frame": frame}
        self.pending.append(record)
        self.backend.invoke(frame, op, args)
        saved = frame.snapshot()
        record["saved"] = saved
        if saved["stage"] != 2:
            raise DirectProcessError("PROCESS_QUERY_UNKNOWN", saved)
        record["state"] = "RETURNED"
        return frame, record, saved

    def _query(self, op, args, label):
        frame, record, saved = self._call(op, args)
        frame.ack()
        record["state"] = "ACKNOWLEDGED"
        if not saved["raw_return"]:
            raise DirectProcessError(label, saved)
        return saved

    def fingerprint(self, process, *, expected_pid=None):
        times = [bytearray(8) for _ in range(4)]
        self.budget.charge("GetProcessTimes", read=32)
        self._query(13, (process, *times), "PROCESS_TIMES")
        image, length = bytearray(1024), bytearray((512).to_bytes(4, "little"))
        self.budget.charge("QueryFullProcessImageNameW", read=1024)
        self._query(14, (process, 0, image, length), "PROCESS_IMAGE")
        count = int.from_bytes(length, "little")
        if count >= 512:
            raise DirectProcessError("PROCESS_IMAGE_WIDTH")
        path = bytes(image[:count * 2]).decode("utf-16-le")
        in_job = bytearray(4)
        self.budget.charge("IsProcessInJob", read=4)
        self._query(10, (process, None, in_job), "PROCESS_JOB")
        result = {"created": int.from_bytes(times[0], "little"),
                  "exited": int.from_bytes(times[1], "little"), "image": path,
                  "in_job": bool(int.from_bytes(in_job, "little"))}
        if expected_pid is not None:
            result["pid"] = expected_pid
        return result

    def _token_info(self, handle, kind, maximum):
        raw, used = bytearray(maximum), bytearray(4)
        self.budget.charge("GetTokenInformation:" + str(kind), read=maximum)
        saved = self._query(29, (handle, kind, raw, maximum, used), "TOKEN_INFORMATION")
        length = int.from_bytes(used, "little")
        if not 0 < length <= maximum or length != saved["raw_transferred"]:
            raise DirectProcessError("TOKEN_INFORMATION_WIDTH", saved)
        return raw, length

    def _sid_at_returned_pointer(self, raw, used, *, nullable):
        if used < 8:
            raise DirectProcessError("TOKEN_SID_POINTER_WIDTH")
        pointer = int.from_bytes(raw[:8], "little")
        if not pointer and nullable:
            return None
        base = self.backend.address(raw)
        offset = pointer - base
        if offset < 8 or offset + 8 > used:
            raise DirectProcessError("TOKEN_SID_POINTER_OUTSIDE_BUFFER")
        count = raw[offset + 1]
        end = offset + 8 + count * 4
        if count > 15 or end > used:
            raise DirectProcessError("TOKEN_SID_LENGTH")
        return owner_sid_text(bytes(raw[offset:end]))

    def _close_token(self, holder, open_frame, open_record):
        if holder.close_attempted:
            raise DirectProcessError("TOKEN_CLOSE_NO_RETRY")
        holder.close_attempted = True
        open_record["state"] = "CLOSE_DISPATCHING"
        self.budget.charge("CloseHandle:query_token")
        frame, record, saved = self._call(19, (holder.value,))
        if not saved["raw_return"]:
            record["state"] = "CLOSE_UNKNOWN"
            open_record["state"] = "CLOSE_UNKNOWN"
            self.budget.retained.append(holder)
            raise DirectProcessError("TOKEN_CLOSE_UNKNOWN", saved)
        holder.closed = True
        record["state"] = "CLOSE_ACCOUNTING"
        open_record["state"] = "CLOSE_ACCOUNTING"
        frame.ack()
        self.budget.released()
        record["state"] = "ACKNOWLEDGED"
        open_frame.ack()
        open_record["state"] = "CLOSED"

    def token(self, process):
        out = bytearray(8)
        # Preserve the original SDK's conservative three-call upfront tariff.
        self.budget.charge("OpenProcessToken_and_user_sid_conversion", calls=3)
        frame, record, saved = self._call(28, (process, 8, out))
        if (not saved["raw_return"] or saved["effect"] != 2 or
                saved["handle0"] in (0, (1 << 64) - 1)):
            record["state"] = "TOKEN_OPEN_UNKNOWN"
            raise DirectProcessError("TOKEN_OPEN_UNKNOWN", saved)
        token = saved["handle0"]
        holder = TokenHold(token)
        record["holder"] = holder
        record["state"] = "HOLD_DISPATCHING"
        try:
            self.budget.hold()
        except BaseException:
            with self.budget._lock:
                self.budget.live_handles += 1
                self.budget.peak_handles = max(self.budget.peak_handles, self.budget.live_handles)
                self.budget.retained.append(holder)
            record["state"] = "HOLD_UNKNOWN"
            raise
        record["state"] = "OWNED"
        try:
            owner_raw, owner_used = self._token_info(token, 1, 512)
            owner = self._sid_at_returned_pointer(owner_raw, owner_used, nullable=False)
            kind_raw, kind_used = self._token_info(token, 8, 4)
            elevated_raw, elevated_used = self._token_info(token, 20, 4)
            app_raw, app_used = self._token_info(token, 29, 4)
            if (kind_used, elevated_used, app_used) != (4, 4, 4):
                raise DirectProcessError("TOKEN_SCALAR_WIDTH")
            package_raw, package_used = self._token_info(token, 31, 64)
            package = self._sid_at_returned_pointer(package_raw, package_used, nullable=True)
            capability_raw, capability_used = self._token_info(token, 30, 1024)
            if capability_used < 4:
                raise DirectProcessError("TOKEN_CAPABILITIES_WIDTH")
            count = int.from_bytes(capability_raw[:4], "little")
            if count > (1024 - 8) // 16 or (count and capability_used < 8 + count * 16):
                raise DirectProcessError("TOKEN_CAPABILITIES_BOUND")
            if package is not None:
                self.budget.charge("package_sid_conversion_and_release", calls=2)
            result = {"user_sid": owner, "type": int.from_bytes(kind_raw, "little"),
                      "elevated": int.from_bytes(elevated_raw, "little"),
                      "appcontainer": bool(int.from_bytes(app_raw, "little")),
                      "package_sid": package, "capability_count": count}
        except BaseException:
            try:
                self._close_token(holder, frame, record)
            except BaseException:
                pass
            raise
        self._close_token(holder, frame, record)
        return result
