"""Candidate R56 atomic-directory bridge with a retained ABI return frame."""


class DirectoryBridgeError(RuntimeError):
    pass


class HandleCell:
    def __init__(self):
        self.value = 0


def atomic_directory(protection, path, sddl, backend, attempt=None):
    """Create one leaf relative to the already pinned parent.

    The surrounding Protection object remains responsible for actual source,
    host, path, handle and budget qualification. An interrupted frame remains
    in pending_creations for explicit evidence-led recovery.
    """
    name = path.name
    if not name or name in (".", "..") or "\\" in name or "/" in name:
        raise DirectoryBridgeError("DIRECTORY_LEAF")
    parent, _ = protection.pin_directory(path.parent)
    frame = backend.Frame()
    pending = {"path": str(path), "returned": HandleCell(), "io_status": None,
               "state": "NOT_ISSUED", "frame": frame}
    if attempt is not None:
        attempt.pending = pending
    protection.pending_creations.append(pending)
    protection.ledger.charge("decode_directory_descriptor_and_release", calls=2)
    with protection.ledger._lock:
        protection.ledger.admit_native(1)
        # Conservative precharge: conversion failure may consume this slot.
        protection.ledger.creation("directories")
        protection.ledger.charge("NtCreateFile_exclusive_directory_original", read=24)
        pending["state"] = "CALL_DISPATCHING"
        backend.invoke(frame, 47, (parent.value, name, sddl))
        saved = frame.snapshot()
        pending["native_saved"] = saved
        if saved["stage"] != 2:
            raise DirectoryBridgeError("DIRECTORY_RETURN_UNKNOWN")
        if not saved["conversion_ok"]:
            if saved["local_memory"]:
                pending["state"] = "LOCAL_FREE_UNKNOWN"
                raise DirectoryBridgeError("DESCRIPTOR_ALLOCATION_UNKNOWN")
            pending["state"] = "NOT_ISSUED"
            frame.ack()
            raise DirectoryBridgeError("DIRECTORY_DESCRIPTOR_CONVERSION_FAILED")
        raw_status = saved["raw_return"]
        status = raw_status - (1 << 32) if raw_status & (1 << 31) else raw_status
        pending["status"] = status
        pending["returned"].value = saved["handle0"]
        pending["io_status"] = {"status": saved["create_io_status"],
                                "information": saved["create_information"]}
        pending["state"] = "RETURNED"
        handle = None
        if saved["handle0"] not in (0, (1 << 64) - 1):
            handle = protection.sdk.OwnedHandle(protection.api, saved["handle0"], "atomic_new_directory")
            protection.pins.append(handle)
        if saved["local_memory"] or saved["local_free_result"] or saved["create_reason"] == 3:
            pending["state"] = "LOCAL_FREE_UNKNOWN"
            raise DirectoryBridgeError("DESCRIPTOR_RELEASE_UNKNOWN")
        if status < 0 or handle is None or saved["create_information"] != 2:
            if status < 0 and saved["handle0"] == 0:
                frame.ack()
            raise DirectoryBridgeError("NT_DIRECTORY_CREATE_%08x" % raw_status)
        pending["state"] = "OWNED_CONFIRMED"
        frame.ack()
        return handle


class CreationAttempt:
    def __init__(self):
        self.pending = None


def _recover_unwound_call(protection, pending):
    """Adopt only a confirmed result of this same-thread, unwound call.

    The native invocation must have been synchronous and its original Python
    call stack must have unwound; this internal helper does not establish an
    independent authority or perform cross-process recovery.
    """
    with protection.ledger._lock:
        if pending is None or not any(row is pending for row in protection.pending_creations):
            return False
        if pending["state"] != "CALL_DISPATCHING" or pending["returned"].value != 0:
            return False
        frame = pending["frame"]
        saved = frame.snapshot()
        if saved.get("stage") != 2 or saved.get("opcode") != 47:
            return False
        if (saved.get("create_step") != 6 or saved.get("conversion_ok") != 1 or
                saved.get("create_reason") != 2 or saved.get("local_memory") != 0 or
                saved.get("local_free_result") != 0 or saved.get("return_kind") != 4 or
                saved.get("raw_return") != 0 or saved.get("create_io_status") != 0 or
                saved.get("create_information") != 2 or saved.get("effect") != 2 or
                saved.get("handle_count") != 1):
            return False
        value = saved.get("handle0")
        if not value or value == (1 << 64) - 1:
            return False
        existing = list(protection.pins) + list(protection.ledger.retained)
        if any(getattr(item, "value", None) == value and not getattr(item, "closed", False)
               for item in existing):
            return False
        # This marker makes any interrupted adoption non-repeatable.
        pending["state"] = "RECOVERY_ADOPTING"
        pending["original_outcome"] = "UNKNOWN"
        pending["native_saved"] = saved
        pending["status"] = 0
        pending["returned"].value = value
        pending["io_status"] = {"status": 0, "information": 2}
        owned = protection.sdk.OwnedHandle(protection.api, value, "recovered_atomic_directory")
        protection.pins.append(owned)
        pending["state"] = "RECOVERY_ACK_PENDING"
        frame.ack()
        pending["state"] = "OWNED_CONFIRMED"
        pending["recovery_outcome"] = "ADOPTED_FOR_CLOSE"
        return True


def directory_with_recovery(protection, path, sddl, backend):
    """Re-raise the original exception after one bounded ownership repair."""
    attempt = CreationAttempt()
    try:
        return atomic_directory(protection, path, sddl, backend, attempt)
    except BaseException:
        try:
            _recover_unwound_call(protection, attempt.pending)
        except BaseException:
            # The original exception is authoritative; incomplete recovery is
            # retained in the pending state and must not be retried blindly.
            pass
        raise
