"""Exercise independent original custody across a real direct-parent handoff."""

import _winapi as win
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys


HERE = Path(__file__).resolve().parent
CODE = runpy.run_path(str(HERE / "nested_original_pull.py"))
CAP = 8192
IMAGE = Path(sys.executable)


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def wire(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii") + b"\n"


def emit(value):
    data = wire(value)
    need(len(data) <= CAP and sys.stdout.buffer.write(data) == len(data), "NESTED_FIXTURE_STDOUT")
    sys.stdout.buffer.flush()


def receive():
    data = sys.stdin.buffer.readline(CAP + 1)
    need(0 < len(data) <= CAP and data.endswith(b"\n"), "NESTED_FIXTURE_STDIN")
    return json.loads(data)


def encode(raw):
    return base64.b64encode(raw).decode("ascii")


def drain(stream):
    data = stream.read(CAP+1)
    need(len(data) <= CAP and stream.read(1) == b"", "NESTED_FIXTURE_STREAM_CAP")
    return data


def spawn(role):
    cmd = [str(IMAGE), "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__)), "--" + role]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            close_fds=True, creationflags=8)


def leaf():
    need(sys.stdin.buffer.read(1) == b"X", "NESTED_LEAF_RELEASE")
    emit({"phase": "LEAF_RETURNED", "pid": os.getpid(), "direct_parent_pid": os.getppid()})


def parent():
    p = spawn("leaf")
    original = int(p._handle)
    proof = CODE["live_birth"](original)
    emit({"step": "OFFER", "leaf_birth": proof, "original_value": original,
          "parent_birth": CODE["live_birth"](win.GetCurrentProcess())})
    command = receive()
    if command == {"step": "DROP_ACCEPTED_PROCESS_HANDLE"}:
        need(CODE["live_birth"](original) == proof, "NESTED_LEAF_MUST_STILL_BE_LIVE")
        p._handle.Close()
        # CPython's fixture wrapper must not poll the transferred process on disposal.
        p._child_created = False
        emit({"step": "PARENT_CREATION_HANDLE_CLOSED", "leaf_still_live_when_closed": True})
        need(receive() == {"step": "RELEASE_LEAF"}, "NESTED_LEAF_START_RELEASE")
        need(p.stdin.write(b"X") == 1, "NESTED_LEAF_RELEASE_SHORT")
        p.stdin.close()
        stdout, stderr = drain(p.stdout), drain(p.stderr)
        p.stdout.close()
        p.stderr.close()
        emit({"step": "LEAF_STREAMS_COMPLETED", "stdout_b64": encode(stdout), "stderr_b64": encode(stderr),
              "stdout_EOF": True, "stderr_EOF": True, "exit_from_parent": None})
    else:
        need(command == {"step": "REJECTED_FIXTURE_CLEANUP"}, "NESTED_PARENT_COMMAND")
        stdout, stderr = p.communicate(input=b"X", timeout=8)
        terminal = CODE["snapshot"](original)
        need(terminal["created"] == proof["created"] and terminal["pid"] == proof["pid"]
             and CODE["wait"](original, 0) == 0 and p.returncode == 0, "NESTED_CLEANUP_TERMINAL")
        p._handle.Close()
        emit({"step": "LEAF_STREAMS_COMPLETED", "stdout_b64": encode(stdout), "stderr_b64": encode(stderr),
              "stdout_EOF": True, "stderr_EOF": True, "exit_from_parent": 0,
              "terminal": terminal, "original_close_returned": True})
    need(receive() == {"step": "PARENT_FINISH"}, "NESTED_PARENT_FINISH")


def issuer():
    for _ in range(2):
        offer = receive()
        ng = CODE["OriginalPull"](offer["parent_copy"], offer["parent_birth"], IMAGE)
        try:
            try:
                bound = ng.pull(offer["source_handle"], offer["leaf_birth"])
            except ValueError as error:
                need(str(error) == "NESTED_CHILD_ORIGINAL_BIRTH" and ng.child is None and ng.close_issued,
                     "NESTED_EXPECTED_DENIAL_AND_CLOSE")
                emit({"step": "HOLDER_REFUSED", "reason": str(error), "provisional_copy_closed": True})
                continue
            emit({"step": "HOLDER_ACK", "bound": bound, "state": ng.state})
            need(receive() == {"step": "PARENT_ORIGINAL_RELEASE_OBSERVED"}, "NESTED_ISSUER_PARENT_RELEASE")
            held = ng.terminal_and_close(0)
            need(held == {"state":"ORIGINAL_STILL_LIVE", "original_closed":False}, "NESTED_COPY_WAS_LIVE_AFTER_CLOSE")
            emit({"step": "HOLDER_STILL_LIVE", **held})
            need(receive() == {"step": "OBSERVE_LEAF_TERMINAL"}, "NESTED_ISSUER_TERMINAL_COMMAND")
            terminal = ng.terminal_and_close(7000)
            emit({"step": "HOLDER_TERMINAL", **terminal})
        finally:
            win.CloseHandle(offer["parent_copy"])
    need(receive() == {"step": "ISSUER_FINISH"}, "NESTED_ISSUER_FINISH")


def send(proc, value):
    message = wire(value)
    need(proc.stdin.write(message) == len(message), "NESTED_CONTROL_WRITE")
    proc.stdin.flush()
    return len(message)


def frame(pool, proc, trace):
    data = pool.submit(proc.stdout.readline, CAP + 1).result(timeout=8)
    need(0 < len(data) <= CAP and data.endswith(b"\n"), "NESTED_CONTROL_FRAME")
    trace.append(data)
    return json.loads(data)


def finish(pool, proc, trace, initial):
    proc.stdin.close()
    fout = pool.submit(drain, proc.stdout)
    ferr = pool.submit(drain, proc.stderr)
    require_code = proc.wait(timeout=10)
    body, errors = fout.result(timeout=3), ferr.result(timeout=3)
    terminal = CODE["snapshot"](int(proc._handle))
    need(require_code == 0 and terminal["pid"] == initial["pid"] and terminal["created"] == initial["created"]
         and int(terminal["exited"]) >= int(initial["created"]) and CODE["wait"](int(proc._handle), 0) == 0,
         "NESTED_WRAPPER_TERMINAL")
    proc.stdout.close()
    proc.stderr.close()
    proc._handle.Close()
    need(not errors and not body, "NESTED_WRAPPER_OUTPUT_SCOPE")
    return {"birth": initial, "terminal": terminal, "exit_code": require_code, "stdout_b64": encode(b"".join(trace) + body),
            "stderr_b64": encode(errors), "stdout_EOF": True, "stderr_EOF": True, "original_close_returned": True}


def main():
    here = HERE / "nested_originals.actual.json"
    need(not here.exists(), "NESTED_FIXTURE_RESULT_PRESENT")
    with (HERE / "fixture.intent.json").open("x", encoding="utf-8") as f:
        json.dump({"scope": "ordinary nested child original-handle pull", "formal_starts": 0, "automatic_retries": 0}, f)
    broker = spawn("issuer")
    broker_birth = CODE["live_birth"](int(broker._handle))
    broker_raw, samples = [], []
    host = win.GetCurrentProcess()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for stale in (False, True):
            p = spawn("parent")
            parent_raw = []
            parent_birth = CODE["live_birth"](int(p._handle))
            offer = frame(pool, p, parent_raw)
            need(offer["step"] == "OFFER" and offer["parent_birth"] == parent_birth, "NESTED_PARENT_BIRTH_FRAME")
            expected = offer["leaf_birth"].copy()
            if stale:
                expected["created"] = str(int(expected["created"]) + 1)
            recipient_handle = win.DuplicateHandle(host, int(p._handle), int(broker._handle),
                                                   CODE["QUERY_WAIT_DUP_PARENT"], False, 0)
            sent = send(broker, {"parent_copy": recipient_handle, "parent_birth": parent_birth,
                                 "leaf_birth": expected, "source_handle": offer["original_value"]})
            answer = frame(pool, broker, broker_raw)
            if stale:
                need(answer == {"step": "HOLDER_REFUSED", "reason": "NESTED_CHILD_ORIGINAL_BIRTH", "provisional_copy_closed": True},
                     "NESTED_STALE_CONTROL")
                sent += send(p, {"step": "REJECTED_FIXTURE_CLEANUP"})
                closed = None
            else:
                need(answer["step"] == "HOLDER_ACK" and answer["bound"]["birth"] == expected
                     and answer["bound"]["direct_parent_pid"] == parent_birth["pid"]
                     and answer["bound"]["granted_access"] == CODE["QUERY_WAIT"], "NESTED_NORMAL_ACK")
                sent += send(p, {"step": "DROP_ACCEPTED_PROCESS_HANDLE"})
                closed = frame(pool, p, parent_raw)
                need(closed == {"step": "PARENT_CREATION_HANDLE_CLOSED", "leaf_still_live_when_closed": True},
                     "NESTED_SOURCE_RELEASE_RECORD")
                sent += send(broker, {"step": "PARENT_ORIGINAL_RELEASE_OBSERVED"})
                held = frame(pool, broker, broker_raw)
                need(held == {"step": "HOLDER_STILL_LIVE", "state": "ORIGINAL_STILL_LIVE", "original_closed": False},
                     "NESTED_RETAINED_ACTUAL_LIVENESS")
                sent += send(p, {"step": "RELEASE_LEAF"})
                sent += send(broker, {"step": "OBSERVE_LEAF_TERMINAL"})
                end = frame(pool, broker, broker_raw)
                need(end["step"] == "HOLDER_TERMINAL" and end["terminal"]["pid"] == expected["pid"]
                     and end["terminal"]["created"] == expected["created"] and end["exit_code"] == 0 and end["original_closed"],
                     "NESTED_HELD_OBJECT_TERMINAL")
            streams = frame(pool, p, parent_raw)
            need(streams["step"] == "LEAF_STREAMS_COMPLETED" and streams["stdout_EOF"] and streams["stderr_EOF"]
                 and not streams["stderr_b64"], "NESTED_LEAF_DUAL_EOF")
            leaf_record = json.loads(base64.b64decode(streams["stdout_b64"], validate=True))
            need(leaf_record == {"phase": "LEAF_RETURNED", "pid": expected["pid"], "direct_parent_pid": parent_birth["pid"]},
                 "NESTED_LEAF_DIRECT_PARENT_OBSERVATION")
            sent += send(p, {"step": "PARENT_FINISH"})
            outer = finish(pool, p, parent_raw, parent_birth)
            samples.append({"stale_control": stale, "offered_birth": expected, "actual_birth": offer["leaf_birth"],
                            "offer_response": answer, "parent_release": closed,
                            "independent_terminal": None if stale else end, "leaf_streams": streams,
                            "parent_original": outer, "control_write_bytes": sent})
        send(broker, {"step": "ISSUER_FINISH"})
        issuer_close = finish(pool, broker, broker_raw, broker_birth)
    row = {"state": "PASS_ACTUAL_NESTED_ORIGINAL_PULL_ONLY", "ordinary_fixture_starts": 5,
           "issuer_original": issuer_close, "cases": samples, "formal_R56_starts": 0,
           "protected_writes": 0, "automatic_retries": 0}
    with here.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(row, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(row["state"])


if __name__ == "__main__":
    actions = {"--parent": parent, "--issuer": issuer, "--leaf": leaf}
    if len(sys.argv) == 2:
        actions[sys.argv[1]]()
    else:
        need(len(sys.argv) == 1, "NESTED_FIXTURE_ARGUMENTS")
        main()
