"""Read fixed public bytes through self-owned anonymous pipe handles."""

from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import types


HERE = Path(__file__).resolve().parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
DRIVER = HERE.parent / "G2_V622_NATIVE_OBSERVER_R7_SHARED_RECORDS_V1" / "observer_driver.source.v622.py"
FILE_READ_DATA = 1
V622_ACCESS = 0x120089
NARROW_ACCESS = V622_ACCESS & ~FILE_READ_DATA
BROKEN_PIPE = 109


def require(fact, issue):
    if not fact:
        raise ValueError(issue)


def record_ref(path, body):
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def actual_sdk():
    raw = SDK.read_bytes()
    require(len(raw) == 187148 and sha256(raw).hexdigest() ==
            "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d", "SDK_BYTES")
    sdk = types.ModuleType("_v637_ordinary_windows_sdk")
    sdk.__file__ = str(SDK)
    sys.modules[sdk.__name__] = sdk
    exec(compile(raw, str(SDK), "exec"), sdk.__dict__)
    return sdk, record_ref(SDK, raw)


def peek(api, reader):
    available = wintypes.DWORD()
    api.budget.charge("fixture_peek", read=4)
    ok = api.PeekNamedPipe(reader.value, None, 0, None, ctypes.byref(available), None)
    return {"ok": bool(ok), "available": available.value, "error": 0 if ok else ctypes.get_last_error()}


def read(api, reader, count):
    data = ctypes.create_string_buffer(count)
    width = wintypes.DWORD()
    api.budget.charge("fixture_read", read=count)
    ok = api.ReadFile(reader.value, data, count, ctypes.byref(width), None)
    facts = {"ok": bool(ok), "requested": count, "returned": width.value,
             "error": 0 if ok else ctypes.get_last_error()}
    return facts, data.raw[:width.value]


def actual_access(api, handle, query):
    data = ctypes.create_string_buffer(56)
    width = wintypes.ULONG()
    api.budget.charge("fixture_NtQueryObject_grant", read=len(data))
    status = query(handle.value, 0, data, len(data), ctypes.byref(width))
    require(status == 0 and width.value == len(data), "QUERY_EXACT_HANDLE_GRANT")
    return struct.unpack_from("<I", data.raw, 4)[0]


def single_reader(api):
    parts = [b"A" * 63 + b"\n", b"B", b"C" * 4094 + b"\n"]
    transfers = []
    with ExitStack() as held:
        reader, writer = api.pipe(child_reads=True)
        held.enter_context(reader)
        held.enter_context(writer)
        for part in parts:
            api.write(writer, part)
            before = peek(api, reader)
            require(before["ok"] and before["available"] == len(part), "SINGLE_READER_PEEK")
            facts, observed = read(api, reader, before["available"])
            require(facts["ok"] and observed == part, "SINGLE_READER_BODY")
            transfers.append(facts)
        writer.close(tail=True)
        eof, _ = read(api, reader, 1)
        require(not eof["ok"] and eof["error"] == BROKEN_PIPE and eof["returned"] == 0, "SINGLE_READER_EOF")
    return {"transfers": transfers, "eof": eof}


def duplicate_case(sdk, api, query, requested_access):
    body = bytes(range(64))
    with ExitStack() as held:
        original, writer = api.pipe(child_reads=True)
        held.enter_context(original)
        held.enter_context(writer)
        alias = wintypes.HANDLE()
        local = api.GetCurrentProcess()
        api.budget.charge("fixture_duplicate_in_own_process")
        api.win(api.DuplicateHandle(local, original.value, local, ctypes.byref(alias), requested_access, False, 0),
                "duplicate self-owned anonymous pipe reader")
        alias_reader = held.enter_context(sdk.OwnedHandle(api, alias.value, "fixture_second_reader"))
        granted = actual_access(api, alias_reader, query)
        require(granted == requested_access, "DUPLICATE_GRANT_CHANGED")
        api.write(writer, body)
        first = peek(api, original)
        alternate = peek(api, alias_reader)
        require(first["ok"] and first["available"] == len(body), "ORIGINAL_PEEK_BEFORE_READ")
        writer.close(tail=True)
        alias_fact, drained = read(api, alias_reader, 17)
        followup, observed = read(api, original, first["available"])
        if requested_access & FILE_READ_DATA:
            require(alternate["ok"] and alternate["available"] == len(body), "READ_CAPABLE_PEEK")
            require(alias_fact["ok"] and drained == body[:17] and observed == body[17:], "DETERMINISTIC_SHORT_READ")
        else:
            require(not alias_fact["ok"] and not drained and observed == body, "NARROW_HANDLE_BODY_UNCHANGED")
        eof, _ = read(api, original, 1)
        require(followup["ok"] and eof["error"] == BROKEN_PIPE and eof["returned"] == 0, "ORIGINAL_EOF")
    return {
        "requested_access": f"0x{requested_access:08x}",
        "granted_access": f"0x{granted:08x}",
        "original_peek_before_alternate_read": first,
        "alternate_peek": alternate,
        "alternate_read": alias_fact,
        "original_read_after_alternate": followup,
        "eof": eof,
        "returned_content_verified": True,
    }


def main():
    output = HERE / "control_pipe.actual.json"
    require(not output.exists(), "PROBE_RECEIPT_ALREADY_PRESENT")
    driver = DRIVER.read_bytes()
    require(sha256(driver).hexdigest() == "1f3a1d786f303529cdaab1788715e44332c45b18a21616d838ff4ae3877a274a"
            and b"ctypes.byref(raw),0x120089,False,0" in driver, "V622_CONTROL_GRANT")
    sdk, sdk_ref = actual_sdk()
    api = sdk.Win32(sdk.new_budget(sdk.default_limits()))
    actor = types.SimpleNamespace(value=api.GetCurrentProcess())
    token = api.token(actor)
    require(token["elevated"] == 0 and token["type"] == 1, "ORDINARY_FIXTURE_PRIMARY_REQUIRED")
    fingerprint = api.fingerprint(actor)
    module = ctypes.WinDLL(r"C:\Windows\System32\ntdll.dll", use_last_error=True)
    query = module.NtQueryObject
    query.restype = wintypes.LONG
    query.argtypes = [wintypes.HANDLE, wintypes.ULONG, wintypes.LPVOID, wintypes.ULONG,
                      ctypes.POINTER(wintypes.ULONG)]
    normal = single_reader(api)
    duplicate = duplicate_case(sdk, api, query, V622_ACCESS)
    narrow = duplicate_case(sdk, api, query, NARROW_ACCESS)
    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_HANDLES_REMAIN")
    evidence = {
        "schema": "g2-v637-anonymous-control-pipe-access/1",
        "state": "READ_CAPABLE_PEEK_REFERENCE_AND_SHORT_TRANSFER_OBSERVED",
        "SDK": sdk_ref,
        "driver": record_ref(DRIVER, driver),
        "scope": record_ref(HERE / "SCOPE.md", (HERE / "SCOPE.md").read_bytes()),
        "actor": fingerprint,
        "pipe": {"kind": "anonymous byte stream", "buffer_request": 4096, "child_reader_shape": True},
        "single_reader": normal,
        "V622_access_control": duplicate,
        "narrow_without_read_data": narrow,
        "meter_before_result_write": api.budget.snapshot(),
        "formal_read_request_cap_changed": False,
        "formal_native_starts": 0, "formal_native_remaining": 1,
        "protected_writes": 0, "formal_role_starts": 0,
    }
    payload = (json.dumps(evidence, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with output.open("xb") as stream:
        require(stream.write(payload) == len(payload), "SHORT_LOCAL_RESULT_WRITE")
    print(json.dumps(record_ref(output, payload), ensure_ascii=False))


if __name__ == "__main__":
    main()
