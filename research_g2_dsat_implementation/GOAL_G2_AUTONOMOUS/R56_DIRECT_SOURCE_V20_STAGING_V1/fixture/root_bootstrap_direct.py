"""Candidate ROOT readonly digest bootstrap using a retained direct ABI slot."""
import msvcrt
import os
import stat


def read_manifest_bootstrap(counter, events, backend, need, stdin, pending):
    """Keep the original 256-call and 4 MiB bootstrap ceilings."""
    def call(site, operation, *args, requested=0):
        need(counter["calls"] + 1 <= 256 and counter["read_bytes"] + requested <= 4194304,
             "ROOT_BOOTSTRAP_CEILING")
        counter["calls"] += 1
        counter["read_bytes"] += requested
        row = {"operation": site, "calls": 1, "read": requested, "state": "ISSUED"}
        events.append(row)
        value = operation(*args)
        row["state"] = "RETURNED"
        return value

    handle = call("manifest_bootstrap.os_handle", msvcrt.get_osfhandle, 0)
    facts = call("manifest_bootstrap.fstat", os.fstat, 0)
    need(handle > 0 and stat.S_ISREG(facts.st_mode) and facts.st_size == 64,
         "ROOT_MANIFEST_DIGEST_REGULAR64")
    # Preserve the old resolver charge even though the externally supplied ABI
    # has already linked ntdll; its actual loading cost remains a separate debt.
    call("manifest_bootstrap.ntdll_resolve_conservative_charge", lambda: None)
    details, frame = bytearray(56), backend.Frame()
    pending["frame"], pending["state"] = frame, "CALL_DISPATCHING"

    def query():
        backend.invoke(frame, 45, (handle, details))
        return frame.result

    status = call("manifest_bootstrap.NtQueryObject", query, requested=56)
    saved = frame.snapshot()
    pending["saved"], pending["state"] = saved, "RETURNED"
    need(saved["stage"] == 2 and saved["opcode"] == 45 and saved["return_kind"] == 4,
         "ROOT_MANIFEST_DIGEST_QUERY_UNKNOWN")
    granted = int.from_bytes(details[4:8], "little")
    need(status == 0 and saved["raw_transferred"] == 56 and granted & 1 and not (granted & 0xD0156),
         "ROOT_MANIFEST_DIGEST_ACCESS")
    frame.ack()
    pending["state"] = "ACKNOWLEDGED"
    del pending["frame"]
    first = call("manifest_bootstrap.read64", os.read, 0, 64, requested=64)
    need(len(first) == 64 and all(c in b"0123456789abcdef" for c in first),
         "ROOT_MANIFEST_DIGEST_SHORT_OR_HEX")
    tail = call("manifest_bootstrap.read1", os.read, 0, 1, requested=1)
    need(tail == b"", "ROOT_MANIFEST_DIGEST_TRAILING_BYTES")
    call("manifest_bootstrap.close", stdin.close)
    need(stdin.closed, "ROOT_MANIFEST_DIGEST_CLOSE_UNCONFIRMED")
    return first.decode("ascii"), {"volume": facts.st_dev, "file_id": facts.st_ino,
        "granted_access": granted, "read_requests": 65, "metadata_requests": 56,
        "eof": True, "stdin_close_returned": True}
