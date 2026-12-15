"""Keep the pinned runtime roster open across one protected ordinary R47 preflight."""

from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = HERE / "observe_protected_preflight.py"
BASE_PIN = (9342, '444b9efaaaf1163e72b7f7f6fc548f59f6f3ea674ba8ff04c837a2fc6153ce93')
CATALOGUE = Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V957_R47_SYSTEM_RUNTIME_PIN_SUCCESSOR_V1\\runtime_origin_catalogue.r957.staged.json')
CATALOGUE_PIN = (46277, 'cabe878ad26345e139eb4ff50d4a832cc109d2a2a9cd958307e581bece4f223e')
READ_CAP = 50 * 1024 * 1024
BLOCK_SIZE = 65536


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(path, pin):
    size, digest = pin
    with path.open("rb", buffering=0) as stream:
        data = stream.read(size + 1)
    need(len(data) == size and sha256(data).hexdigest() == digest, "V853_INPUT_PIN")
    return data


def base_definitions():
    ns = {"__name__": "_v853_v851", "__file__": str(BASE)}
    exec(compile(pinned(BASE, BASE_PIN), str(BASE), "exec"), ns)
    return ns


def hold_runtime(stack, kit, current, dll, entry, meter, streams):
    path = Path(entry["path"])
    stream = stack.enter_context(kit["hold_read"](path))
    streams.append(stream)
    observed = current["identity"](dll, stream)
    need(observed == entry["identity"], "V853_RUNTIME_ORIGINAL_ID")
    digest = sha256()
    remaining = entry["bytes"]
    for_read = remaining + 1
    need(meter["body_and_eof_requested"] + for_read <= READ_CAP, "V853_READ_CAP")
    while remaining:
        width = min(BLOCK_SIZE, remaining)
        meter["read_calls"] += 1
        meter["body_and_eof_requested"] += width
        chunk = stream.read(width)
        need(len(chunk) == width, "V853_RUNTIME_READ_LENGTH")
        digest.update(chunk)
        remaining -= width
    meter["read_calls"] += 1
    meter["body_and_eof_requested"] += 1
    need(not stream.read(1) and digest.hexdigest() == entry["sha256"], "V853_RUNTIME_BODY_OR_EOF")
    return {"path": str(path), "identity": observed, "bytes": entry["bytes"], "sha256": entry["sha256"], "eof": True}



def check_ordinary_primary(runtime):
    need(Path(sys.executable) == runtime and sys.version_info[:3] == (3, 12, 14)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,
         "V855_FIXED_RUNTIME")
    kernel = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
    advapi = ctypes.WinDLL("advapi32.dll", use_last_error=True, winmode=0x00000800)
    handle, dword = ctypes.c_void_p, ctypes.c_uint32
    current = kernel.GetCurrentProcess
    current.argtypes, current.restype = [], handle
    open_token = advapi.OpenProcessToken
    open_token.argtypes, open_token.restype = [handle, dword, ctypes.POINTER(handle)], ctypes.c_int
    query = advapi.GetTokenInformation
    query.argtypes = [handle, ctypes.c_int, ctypes.c_void_p, dword, ctypes.POINTER(dword)]
    query.restype = ctypes.c_int
    close = kernel.CloseHandle
    close.argtypes, close.restype = [handle], ctypes.c_int
    token = handle()
    need(open_token(current(), 8, ctypes.byref(token)), "V855_OWN_PRIMARY_TOKEN")
    result = []
    try:
        for information_class in (8, 20):
            value, size = dword(), dword()
            need(query(token, information_class, ctypes.byref(value), 4, ctypes.byref(size))
                 and size.value == 4, "V855_OWN_TOKEN_INFORMATION")
            result.append(value.value)
    finally:
        need(close(token), "V855_OWN_TOKEN_CLOSE")
    need(result == [1, 0], "V855_ORDINARY_PRIMARY_TOKEN_REQUIRED")


def main(expected_sha):
    current = base_definitions()
    collector_path = current["COLLECTOR"]
    collector = current["definitions"](collector_path, pinned(collector_path, current["PINS"][collector_path]))
    check_ordinary_primary(collector["RUNTIME"])
    prior = collector["load_previous"]()
    helpers = collector["pinned_definitions"](prior, "helpers", collector["open_read"])
    _, kit = helpers["definitions"]("process")
    if len(sys.argv) == 4 and sys.argv[1] == "--child":
        return current["run_child"](kit, sys.argv[2], sys.argv[3])

    need(len(sys.argv) == 3 and sys.argv[1] == "--one-ordinary-fixture", "V853_ARGUMENTS")
    own = Path(__file__).read_bytes()
    need(sha256(own).hexdigest() == expected_sha, "V853_FIXTURE_SOURCE")
    current["HERE"] = HERE
    current["__file__"] = str(Path(__file__).resolve())
    collector["HERE"] = HERE
    need(current["run_parent"].__globals__["HERE"] == collector["collect_original"].__globals__["HERE"] == HERE,
         "V853_ARCHIVE_DIRECTORY")
    guard_intent = HERE / "source_guard.intent.json"
    need(not guard_intent.exists() and not (HERE / "fixture.execution.intent.json").exists(), "V853_ALREADY_ATTEMPTED")
    catalogue = json.loads(pinned(CATALOGUE, CATALOGUE_PIN))["files"]
    need(len(catalogue) == len({entry["path"] for entry in catalogue}) == 152
         and all(type(entry["bytes"]) is int and entry["bytes"] >= 0 for entry in catalogue)
         and sum(entry["bytes"] + 1 for entry in catalogue) <= READ_CAP, "V853_RUNTIME_ROSTER")
    intent = helpers["document"](guard_intent, {"fixture_source_bytes": len(own), "fixture_sha256": expected_sha,
        "catalogue_sha256": CATALOGUE_PIN[1], "runtime_handles_max": 152, "requested_bytes_cap": READ_CAP,
        "one_ordinary_preflight_max": 1, "formal_starts": 0, "automatic_retries": 0})
    dll = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
    frequency = current["qpc"](dll, "QueryPerformanceFrequency")
    demand = {"read_calls": 0, "body_and_eof_requested": 0}
    streams, entries = [], []
    issue = None
    after = None
    started = current["qpc"](dll, "QueryPerformanceCounter")
    try:
        with ExitStack() as stack:
            for entry in catalogue:
                entries.append(hold_runtime(stack, kit, current, dll, entry, demand, streams))
            ready = current["qpc"](dll, "QueryPerformanceCounter")
            need(current["run_parent"](collector, prior, helpers, kit, expected_sha) == 0, "V853_PRECHECK_ARCHIVE")
            for stream, entry in zip(streams, entries, strict=True):
                need(current["identity"](dll, stream) == entry["identity"], "V853_RUNTIME_ORIGINAL_CHANGED")
                entry["same_original_after_archive"] = True
            after = current["qpc"](dll, "QueryPerformanceCounter")
    except (OSError, ValueError, RuntimeError) as error:
        issue = {"type": type(error).__name__, "stage_code": str(error)[:160]}
    closed = current["qpc"](dll, "QueryPerformanceCounter")
    complete = issue is None and len(entries) == 152 and all(stream.closed for stream in streams) and after is not None
    state = "PASS_PROTECTED_PREFLIGHT_RUNTIME_ORIGINALS_HELD" if complete and closed - started < 12 * frequency else "UNKNOWN_NO_RETRY"
    helpers["document"](HERE / "source_guard.actual.json", {
        "state": state, "issue": issue, "intent": intent, "runtime_sources": entries,
        "guard_measure": {**demand, "initial_opened": len(streams), "close_confirmed": sum(s.closed for s in streams),
                          "native_file_id_queries_observed": len(entries) * 2 if complete else None},
        "qpc_frequency": frequency, "before_open_qpc": str(started),
        "ready_before_create_qpc": str(ready) if complete else None,
        "after_inner_archive_original_recheck_qpc": str(after) if after is not None else None,
        "after_outer_guard_close_qpc": str(closed), "preflight_archive_complete": complete,
        "formal_starts": 0, "automatic_retries": 0})
    print(state)
    return int(state == "UNKNOWN_NO_RETRY")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[2] if len(sys.argv) >= 3 else ""))
