"""Read exact archive originals and pass actual read-close timing to V922."""

import _winapi
from contextlib import ExitStack
import ctypes as ct
from hashlib import sha256
import msvcrt
import os
import stat


SLOTS = {
    "fixture.terminal.actual.json": 16384,
    "fixture.stdout.raw": 1024,
    "fixture.stderr.raw": 1024,
    "archive.summary.actual.json": 65536,
    "archive.tail.actual.json": 8192,
}
MARKER = "archive.tail.actual.json"
KERNEL = ct.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def query_counter(name):
    query = getattr(KERNEL, name)
    query.argtypes = (ct.POINTER(ct.c_int64),)
    query.restype = ct.c_int
    value = ct.c_int64()
    need(query(ct.byref(value)) and value.value > 0, "R47_ARCHIVE_QPC_RESULT")
    return value.value


def counter():
    return query_counter("QueryPerformanceCounter")


def file_id(stream):
    query = KERNEL.GetFileInformationByHandleEx
    query.argtypes = (ct.c_void_p, ct.c_int, ct.c_void_p, ct.c_uint32)
    query.restype = ct.c_int
    info = (ct.c_ubyte * 24)()
    handle = msvcrt.get_osfhandle(stream.fileno())
    need(query(handle, 18, info, len(info)), "R47_ARCHIVE_FILE_ID_QUERY")
    return bytes(info).hex()


def open_read(directory, name):
    need(name in SLOTS, "R47_ARCHIVE_READ_SLOT")
    raw = _winapi.CreateFile(str(directory / name), 0x80000000, 1, None, 3, 0x00200000, None)
    try:
        fd = msvcrt.open_osfhandle(raw, os.O_RDONLY | os.O_BINARY | os.O_NOINHERIT)
    except BaseException:
        _winapi.CloseHandle(raw)
        raise
    try:
        return os.fdopen(fd, "rb", buffering=0)
    except BaseException:
        os.close(fd)
        raise


def stamp(info):
    return (info.st_mode, info.st_size, info.st_ino, info.st_dev, info.st_nlink,
            info.st_mtime_ns, getattr(info, "st_file_attributes", 0))


def read_original(stream, name, expected):
    need(set(expected) == {"identity","bytes","sha256"} and type(expected["bytes"]) is int
         and 0 <= expected["bytes"] <= SLOTS[name], "R47_ARCHIVE_READ_LIMIT")
    before = os.fstat(stream.fileno())
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size == expected["bytes"]
         and not getattr(before,"st_file_attributes",0) & 0x400, "R47_ARCHIVE_READ_FILE_SHAPE")
    identity = file_id(stream)
    need(identity == expected["identity"], "R47_ARCHIVE_PHYSICAL_FILE_ID")
    data = stream.read(before.st_size) if before.st_size else b""
    need(len(data) == before.st_size and not stream.read(1), "R47_ARCHIVE_READ_EOF")
    actual_digest = sha256(data).hexdigest()
    need(actual_digest == expected["sha256"], "R47_ARCHIVE_READ_DIGEST")
    need(stamp(os.fstat(stream.fileno())) == stamp(before) and file_id(stream) == identity,
         "R47_ARCHIVE_READ_ORIGINAL_CHANGED")
    return data, {"identity":identity,"bytes":len(data),"sha256":actual_digest,"eof":True}


def assess_files(directory, binding, routed, expected, assess):
    """Use file references from the independently qualified archive writer."""
    need(set(expected) == set(SLOTS), "R47_ARCHIVE_READBACK_SCOPE")
    frequency = query_counter("QueryPerformanceFrequency")
    need(binding["frequency_hz"] == frequency, "R47_ARCHIVE_QPC_FREQUENCY")
    bodies, observed = {}, {}
    with ExitStack() as held:
        for name in SLOTS:
            stream = held.enter_context(open_read(directory,name))
            if name == MARKER:
                marker_open = counter()
            bodies[name],observed[name] = read_original(stream,name,expected[name])
    closing = counter()
    marker = {**observed[MARKER],"start_qpc":binding["start_qpc"],"frequency_hz":frequency,
              "independent_open_qpc":marker_open,"independent_close_qpc":closing,"close_returned":True}
    verdict = assess(binding,routed,bodies["fixture.terminal.actual.json"],
                     {lane:bodies[f"fixture.{lane}.raw"] for lane in ("stdout","stderr")},
                     bodies["archive.summary.actual.json"],bodies[MARKER],expected[MARKER],marker)
    return {"verdict":verdict,"file_observations":observed,"all_reader_handles_closed":True,
            "requested_body_and_eof_bytes":sum(row["bytes"]+1 for row in observed.values()),
            "independent_close_qpc":closing}
