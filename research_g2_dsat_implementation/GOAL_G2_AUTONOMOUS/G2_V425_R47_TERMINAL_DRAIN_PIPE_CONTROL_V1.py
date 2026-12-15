"""Verify the helper on real pipes with modeled child state, without a process."""

import base64
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT / "G2_V425_R47_TERMINAL_DRAIN_CAPTURE_V1.py"
OUT = ROOT / "G2_V425_R47_TERMINAL_DRAIN_V1"


def main():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "561a7e684fdaec3cec517717a3c88796a1db1580539cb59b4288f7109cff82b0"
    support = {"__name__": "_fixture_support", "__file__": str(PREVIOUS)}
    exec(compile(raw, str(PREVIOUS), "exec"), support)
    env, payload = support["bind"](), support["PAYLOAD"]
    receipt = OUT / "independent_pipe_control.actual.json"
    assert not receipt.exists()
    k = c.WinDLL("kernel32", use_last_error=True)
    declarations = {
        "CreatePipe": (w.BOOL, [c.POINTER(w.HANDLE), c.POINTER(w.HANDLE), w.LPVOID, w.DWORD]),
        "WriteFile": (w.BOOL, [w.HANDLE, w.LPVOID, w.DWORD, w.LPDWORD, w.LPVOID]),
        "PeekNamedPipe": (w.BOOL, [w.HANDLE, w.LPVOID, w.DWORD, w.LPDWORD, w.LPDWORD, w.LPDWORD]),
        "ReadFile": (w.BOOL, [w.HANDLE, w.LPVOID, w.DWORD, w.LPDWORD, w.LPVOID]),
        "CloseHandle": (w.BOOL, [w.HANDLE]),
    }
    for name, (result, args) in declarations.items():
        fn = getattr(k, name)
        fn.restype, fn.argtypes = result, args

    class Api:
        def __init__(self):
            self.calls, self.bytes = [], []

        def call(self, name, *args):
            assert name == "PeekNamedPipe"
            self.calls.append(name)
            return bool(k.PeekNamedPipe(*args)), c.get_last_error()

        def check(self, name, *args):
            assert name == "ReadFile"
            self.calls.append(name)
            self.bytes.append(args[2])
            if not k.ReadFile(*args):
                raise c.WinError(c.get_last_error())

    readers, writers = {}, {}
    live, close_attempted = set(), set()
    rows = []
    result = {"state": "UNKNOWN_NO_RETRY", "actual_child_starts": 0, "formal_R47_starts": 0, "rows": rows}

    def close(handle):
        assert handle in live and handle not in close_attempted
        close_attempted.add(handle)
        assert k.CloseHandle(handle)
        live.remove(handle)
        close_attempted.remove(handle)

    def visible():
        projection = {}
        for key, handle in readers.items():
            available = w.DWORD()
            assert k.PeekNamedPipe(handle, None, 0, None, c.byref(available), None)
            projection[key] = available.value
        return projection

    def run(label, terminal=True, elapsed=114, pending=False):
        api, metered = Api(), support["FileCalls"]()
        policy = {"_explicit_io": metered, "observer": {"max_drain_chunks": 2, "pipe_chunk_bytes": 64},
                  "evidence": {"stdout_raw_bytes": 64, "stderr_raw_bytes": 64, "max_record_bytes": 1024,
                               "witness_bytes": 4096, "failure_reserve_bytes": 512}}
        owner = env["OutputController"](api, support["Clock"](elapsed), policy)
        owner.handles = {key + "_read": handle for key, handle in readers.items()}
        if pending:
            owner.raw_prefixes["stdout"]["pending"] = {"fixture_state_only": True}
        witness = OUT / (label + ".pipe_only_witness.jsonl")
        with witness.open("xb", buffering=0) as f:
            owner.stream = f
            owner.drain_terminal_once(types.SimpleNamespace(process=1, exited=terminal, resumed=False))
        return owner, api, witness.read_bytes()

    support["seal"](OUT / "pipe_only.slot.json",
                    {"explicit_control_invocations": 4, "child_starts": 0, "retry": False})
    try:
        for tag, data in payload.items():
            reader, writer = w.HANDLE(), w.HANDLE()
            assert k.CreatePipe(c.byref(reader), c.byref(writer), None, 4096)
            readers[tag], writers[tag] = reader.value, writer.value
            live.update((reader.value, writer.value))
            count = w.DWORD()
            assert k.WriteFile(writer, c.create_string_buffer(data), len(data), c.byref(count), None)
            assert count.value == len(data)
        expected = {key: len(raw) for key, raw in payload.items()}
        for label, args in (
            ("model_running", {"terminal": False}),
            ("model_expired", {"elapsed": 115}),
            ("model_pending_prefix", {"pending": True}),
        ):
            assert visible() == expected
            owner, api, data = run(label, **args)
            assert not api.calls and not owner.io.calls and not data and visible() == expected
            rows.append({"case": label, "pipe_before_and_after": expected, "controller_calls": 0,
                         "file_operations": 0})
        for writer in writers.values():
            close(writer)
        owner, api, body = run("model_terminal_live_pipes")
        records = [json.loads(line) for line in body.splitlines()]
        assert len(records) == 2 and owner.eof == {"stdout": True, "stderr": True}
        head = "0" * 64
        for index, (tag, data) in enumerate(payload.items()):
            record = records[index]
            digest = record.pop("sha256")
            assert support["sha"](env["canonical"](record)) == digest and record["previous_sha256"] == head
            assert record["stage"] == "CHILD_" + tag.upper() and record["seq"] == index + 1
            assert base64.b64decode(record["value"]["base64"], validate=True) == data
            assert owner.raw_prefixes[tag]["persisted_bytes"] == len(data) and not owner.raw_prefixes[tag]["pending"]
            head = digest
        assert owner.io.persisted_serialized == len(body)
        assert sum(api.bytes) == sum(expected.values()) and api.calls.count("ReadFile") == 2
        result.update(state="PASS_REAL_PIPES_MODELED_TERMINAL_STATE", eof=owner.eof,
                      requested_bytes=api.bytes, committed_raw=expected,
                      native_calls=api.calls, file_calls=owner.io.calls,
                      witness={"bytes": len(body), "sha256": support["sha"](body)})
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    finally:
        for handle in tuple(live - close_attempted):
            try:
                close(handle)
            except Exception as error:
                result["close_issue"] = str(error)[:256]
        result["live_fixture_pipe_handles"] = len(live)
        if live:
            result["state"] = "UNKNOWN_NO_RETRY"
        support["seal"](receipt, result)
    print(json.dumps({"state": result["state"], "refusals": len(rows),
                      "eof": result.get("eof"), "read_bytes": result.get("requested_bytes")}))
    return 0 if result["state"].startswith("PASS") else 2


if __name__ == "__main__":
    raise SystemExit(main())
