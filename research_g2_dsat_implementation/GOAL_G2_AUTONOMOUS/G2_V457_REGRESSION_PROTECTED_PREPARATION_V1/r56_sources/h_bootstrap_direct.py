"""Candidate H digest bootstrap using the fixed NtQueryObject ABI slot."""
import msvcrt
import os
import stat


def read_root_digest(io_state, io_call, backend, require, stdin):
    """Read H's inherited 64-byte digest; caller qualifies the backend first."""
    handle = io_call("bootstrap.os_handle", msvcrt.get_osfhandle, 0)
    facts = io_call("bootstrap.fstat", os.fstat, 0)
    require(handle > 0 and stat.S_ISREG(facts.st_mode) and facts.st_size == 64,
            "ROOT_DIGEST_REGULAR64")
    details = bytearray(56)
    frame = backend.Frame()
    io_state["bootstrap_native_frame"] = frame
    io_state["bootstrap_native_state"] = "CALL_DISPATCHING"
    io_state["bootstrap_native_calls"] = 1
    io_state["read_bytes"] += 56

    def query():
        backend.invoke(frame, 45, (handle, details))
        return frame.result

    status = io_call("bootstrap.NtQueryObject", query)
    saved = frame.snapshot()
    io_state["bootstrap_query_record"] = saved
    io_state["bootstrap_native_state"] = "RETURNED"
    require(saved["stage"] == 2 and saved["opcode"] == 45 and saved["return_kind"] == 4,
            "ROOT_DIGEST_QUERY_UNKNOWN")
    granted = int.from_bytes(details[4:8], "little")
    require(status == 0 and saved["raw_transferred"] == 56 and granted & 1 and not (granted & 0xD0156),
            "ROOT_DIGEST_ACCESS")
    frame.ack()
    del io_state["bootstrap_native_frame"]
    io_state["read_bytes"] += 64
    raw = io_call("bootstrap.read64", os.read, 0, 64)
    require(len(raw) == 64 and all(c in b"0123456789abcdef" for c in raw), "ROOT_DIGEST_SHORT_OR_HEX")
    io_state["read_bytes"] += 1
    tail = io_call("bootstrap.read1", os.read, 0, 1)
    require(tail == b"", "ROOT_DIGEST_TRAILING_BYTES")
    io_call("bootstrap.close", stdin.close)
    io_state["bootstrap"] = {"read_requests": 65, "metadata_requests": 56, "eof": True,
                             "volume": facts.st_dev, "file_id": facts.st_ino, "granted_access": granted}
    return raw.decode("ascii")
