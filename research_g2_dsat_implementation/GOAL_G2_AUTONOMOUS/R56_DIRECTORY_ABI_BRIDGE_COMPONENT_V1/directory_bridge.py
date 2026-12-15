"""Candidate R56 atomic-directory bridge with a retained ABI return frame."""


class DirectoryBridgeError(RuntimeError):
    pass


class HandleCell:
    def __init__(self):
        self.value = 0


def atomic_directory(protection, path, sddl, backend):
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
