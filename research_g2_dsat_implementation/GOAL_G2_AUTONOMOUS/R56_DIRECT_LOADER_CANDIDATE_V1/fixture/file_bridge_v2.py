"""Candidate R56 CREATE_NEW bridge with an explicitly retained return frame."""


class FileBridgeError(RuntimeError):
    def __init__(self, reason, record=None):
        super().__init__(reason)
        self.reason, self.record = reason, record


class Attempt:
    def __init__(self):
        self.pending = None


def _open_exclusive(protection, path, sddl, backend, attempt):
    frame = backend.Frame()
    pending = {"path": str(path), "state": "NOT_ISSUED", "returned": 0,
               "frame": frame, "owned": None}
    attempt.pending = pending
    protection.pending_files.append(pending)
    with protection.ledger._lock:
        protection.ledger.admit_native(1)
        protection.ledger.charge("decode_create_descriptor_and_release", calls=2)
        protection.ledger.creation("files")
        protection.ledger.charge("CreateFileW")
        pending["state"] = "CALL_DISPATCHING"
        backend.invoke(frame, 48, (str(path), sddl))
        saved = frame.snapshot()
        pending["native_saved"] = saved
        if saved["stage"] != 2:
            raise FileBridgeError("FILE_RETURN_UNKNOWN", saved)
        if not saved["conversion_ok"]:
            if saved["local_memory"]:
                pending["state"] = "LOCAL_FREE_UNKNOWN"
                raise FileBridgeError("FILE_DESCRIPTOR_ALLOCATION_UNKNOWN", saved)
            pending["state"] = "NOT_ISSUED"
            frame.ack()
            raise FileBridgeError("FILE_DESCRIPTOR_CONVERSION_FAILED", saved)
        pending["returned"] = saved["handle0"]
        pending["state"] = "RETURNED"
        handle = None
        if saved["handle0"] not in (0, (1 << 64) - 1):
            handle = protection.sdk.OwnedHandle(protection.api, saved["handle0"], str(path))
            protection.pins.append(handle)
            pending["owned"] = handle
        if saved["local_memory"] or saved["local_free_result"] or saved["create_reason"] == 3:
            pending["state"] = "LOCAL_FREE_UNKNOWN"
            raise FileBridgeError("FILE_DESCRIPTOR_RELEASE_UNKNOWN", saved)
        if handle is None or saved["effect"] != 2:
            if saved["handle0"] in (0, (1 << 64) - 1):
                frame.ack()
            raise FileBridgeError("FILE_CREATE_FAILED", saved)
        pending["state"] = "ACK_PENDING"
        frame.ack()
        pending["state"] = "OWNED_CONFIRMED"
        return handle


def _recover_unwound_call(protection, pending):
    """Adopt only this same-thread synchronous invocation's confirmed result."""
    with protection.ledger._lock:
        if pending is None or not any(row is pending for row in protection.pending_files):
            return False
        if pending["state"] != "CALL_DISPATCHING" or pending["returned"] != 0:
            return False
        frame = pending["frame"]
        saved = frame.snapshot()
        if (saved.get("stage") != 2 or saved.get("opcode") != 48 or
                saved.get("create_step") != 6 or saved.get("conversion_ok") != 1 or
                saved.get("create_reason") != 2 or saved.get("local_memory") != 0 or
                saved.get("local_free_result") != 0 or saved.get("return_kind") != 1 or
                saved.get("effect") != 2 or saved.get("handle_count") != 1):
            return False
        value = saved.get("handle0")
        if not value or value == (1 << 64) - 1 or value != saved.get("raw_return"):
            return False
        existing = list(protection.pins) + list(protection.ledger.retained) + [protection.ordinary]
        if any(getattr(item, "value", None) == value and not getattr(item, "closed", False)
               for item in existing):
            return False
        pending["state"] = "RECOVERY_ADOPTING"
        pending["original_outcome"] = "UNKNOWN"
        pending["native_saved"] = saved
        pending["returned"] = value
        owned = protection.sdk.OwnedHandle(protection.api, value, "recovered_exclusive_file")
        protection.pins.append(owned)
        pending["owned"] = owned
        pending["state"] = "RECOVERY_ACK_PENDING"
        frame.ack()
        pending["state"] = "OWNED_CONFIRMED"
        pending["recovery_outcome"] = "ADOPTED_FOR_CLOSE"
        return True


def open_exclusive_with_recovery(protection, path, sddl, backend):
    """Preserve the original exception after at most one synchronous adoption."""
    attempt = Attempt()
    try:
        return _open_exclusive(protection, path, sddl, backend, attempt)
    except BaseException:
        try:
            _recover_unwound_call(protection, attempt.pending)
        except BaseException:
            pass
        raise


def check_file_states(protection):
    """Reject every unresolved file-creation record after tracked close."""
    for pending in protection.pending_files:
        state = pending["state"]
        if state == "NOT_ISSUED" and pending["returned"] == 0:
            continue
        if (state == "RETURNED" and pending["returned"] == (1 << 64) - 1 and
                pending["native_saved"]["last_error"] in (80, 183)):
            continue
        if state == "OWNED_CONFIRMED" and pending["owned"] in protection.pins and pending["owned"].closed:
            continue
        raise FileBridgeError("FILE_RETURN_SLOT_UNKNOWN")


def close_files_checked(protection):
    protection.close()
    check_file_states(protection)
