"""Verify one R47 ordinary original with delayed stdout completion."""
import _winapi as win
from contextlib import ExitStack
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V828 = ROOT / "G2_V828_R47_R812_BOUNDED_OUTER_COLLECTOR_V1" / "check_r812_normal_outer.py"
V828_SHA = "81ec10707b862472a3df0db95cd83bf09f7bbb00891dcb71086f80a154ea51d9"
CAPS = ("stdout", "stderr")
PAYLOAD = {"stdout": bytes.fromhex("5238323900ff0a"), "stderr": bytes.fromhex("523832392d450a")}
CHILD = r"""
import msvcrt, os, sys
if sys.stdin.buffer.read(2) != b"X":
    raise SystemExit(3)
for fd, payload in ((1, b"R829\x00\xff\n"), (2, b"R829-E\n")):
    msvcrt.setmode(fd, os.O_BINARY)
    if os.write(fd, payload) != len(payload):
        raise SystemExit(4)
raise SystemExit(37)
"""


def need(ok, issue):
    if not ok:
        raise RuntimeError(issue)


def load_collector():
    with V828.open("rb", buffering=0) as stream:
        raw = stream.read(17511)
    need(len(raw) == 17510 and sha256(raw).hexdigest() == V828_SHA, "V829_COLLECTOR_PIN")
    ns = {"__name__": "_v829_selected_collector", "__file__": str(V828)}
    exec(compile(raw, str(V828), "exec", dont_inherit=True), ns)
    need(tuple(ns["CAPS"]) == CAPS, "V829_COLLECTOR_LANE_ORDER")
    return ns


def make_pipe(stack):
    read_fd, write_fd = os.pipe()
    reader = stack.enter_context(os.fdopen(read_fd, "rb", buffering=0))
    writer = stack.enter_context(os.fdopen(write_fd, "wb", buffering=0))
    return reader, writer


def freeze_entry(ns):
    fixture = Path(__file__).resolve()
    body = fixture.read_bytes()
    record = {"scope": "one CP312 delayed-EOF original", "known_exit": 37, "ordinary_starts_max": 1,
              "automatic_retries": 0, "formal_R47_starts": 0, "work_seconds": 1.25, "tail_seconds": 2,
              "fixture_source_bytes": len(body), "fixture_sha256": sha256(body).hexdigest(),
              "baseline_collector_sha256": V828_SHA, "synthetic_child_sha256": sha256(CHILD.encode()).hexdigest()}
    return ns["document"](HERE / "fixture.execution.intent.json", record)


def capture_stop(ns, view, deadline, lanes, meter):
    try:
        ns["drain"](view, deadline, lanes, meter)
    except ValueError as error:
        need(str(error) == "V810_OUTER_DEADLINE", "V829_UNEXPECTED_STOP")
    else:
        raise RuntimeError("V829_PREMATURE_COMPLETE")
    need(not lanes["stdout"]["EOF"] and lanes["stderr"]["EOF"]
         and all(bytes(lanes[lane]["raw"]) == PAYLOAD[lane] for lane in CAPS), "V829_SCOPE_OF_UNKNOWN")


def main():
    need(sys.argv[1:] == ["--one-ordinary-fixture"], "V829_ARGUMENTS")
    need(not (HERE / "fixture.execution.intent.json").exists(), "V829_ALREADY_ATTEMPTED")
    ns = load_collector()
    _, kit = ns["definitions"]("process")
    source = ns["RUNTIME"]
    with ExitStack() as held:
        exe = held.enter_context(kit["hold_read"](source))
        profile = held.enter_context(kit["hold_read"](source.with_name("python312._pth")))
        binary, pth = exe.read(107313), profile.read(12)
        need(len(binary) == 107312 and sha256(binary).hexdigest() == kit["EXE_SHA"]
             and len(pth) == 11 and sha256(pth).hexdigest() == kit["PROFILE_SHA"], "V829_FIXED_RUNTIME")
        intent = freeze_entry(ns)
        out_reader, out_writer = make_pipe(held)
        err_reader, err_writer = make_pipe(held)
        epoch = monotonic()
        cutoff = epoch + 1.25
        proc = subprocess.Popen([str(source), "-I", "-S", "-B", "-u", "-X", "utf8", "-c", CHILD],
                                cwd=HERE,stdin=subprocess.PIPE,stdout=out_writer,stderr=err_writer,
                                creationflags=subprocess.CREATE_NO_WINDOW,close_fds=True,bufsize=0)
        original = proc._handle
        owned_terminal = False
        try:
            err_writer.close()
            birth = kit["native_stamp"](original)
            need(birth["pid"] == proc.pid and birth["exited"] == "0"
                 and kit["native_image"](original) == source, "V829_ORIGINAL_BIRTH")
            view=SimpleNamespace(_handle=original,stdout=out_reader,stderr=err_reader)
            lanes = {name: {"raw": bytearray(), "EOF": False, "PeekNamedPipe": 0,
                            "ReadFile": 0, "read_requested": 0} for name in CAPS}
            normal = {"rounds": 0, "WaitForSingleObject": 0}
            need(proc.stdin.write(b"X") == 1, "V829_RELEASE")
            proc.stdin.close()
            capture_stop(ns, view, cutoff, lanes, normal)
            observed = monotonic()
            need(observed >= cutoff and win.WaitForSingleObject(original, 0) == 0 and not original.closed,
                 "V829_ORIGINAL_TERMINAL_BEFORE_CUSTODY")
            at_cutoff = kit["native_stamp"](original)
            need(at_cutoff["pid"] == birth["pid"] and at_cutoff["created"] == birth["created"]
                 and int(at_cutoff["exited"]) > int(birth["created"]) and win.GetExitCodeProcess(original)==37,
                 "V829_CUTOFF_TERMINAL_ORIGINAL")
            first_raw = {name: ns["record"](HERE / f"{name}.cutoff.raw", bytes(lanes[name]["raw"])) for name in CAPS}
            first_lanes = {name: {key: value for key,value in lanes[name].items() if key != "raw"} for name in CAPS}
            stop = ns["document"](HERE / "cutoff.actual.json",
                {"state": "UNKNOWN_NO_RETRY", "reason": "V810_OUTER_DEADLINE", "intent": intent,
                 "birth": birth, "original_terminal": at_cutoff, "known_process_exit": 37,
                 "original_handle_retained": True, "stdout_writer_retained": not out_writer.closed,
                 "work_cutoff_seconds": 1.25, "cutoff_observed_seconds": observed-epoch,"work_poll_meter": normal,
                 "lanes": first_lanes, "raw_binary_prefixes": first_raw})
            tail_epoch = monotonic()
            out_writer.close()
            tail = {"rounds": 0, "WaitForSingleObject": 0}
            exit_code = ns["drain"](view, tail_epoch + 2, lanes, tail)
            end = kit["native_stamp"](original)
            need(exit_code == 37 and end == at_cutoff and all(lane["EOF"] for lane in lanes.values()),
                 "V829_FINAL_SAME_ORIGINAL_AND_EOF")
            need(all(bytes(lanes[name]["raw"]) == PAYLOAD[name] and lanes[name]["ReadFile"] == first_lanes[name]["ReadFile"]
                     for name in CAPS), "V829_TAIL_NEW_READS")
            memory=ns["process_memory"](original)
            end_rows={name:{key:value for key,value in lanes[name].items() if key!="raw"} for name in CAPS}
            proc.returncode = exit_code
            original.Close()
            owned_terminal = True
        except BaseException as error:
            if not proc.stdin.closed:
                proc.stdin.close()
            if win.WaitForSingleObject(original, 0) != 0:
                proc.kill()
            if win.WaitForSingleObject(original, 2000) != 0:
                while win.WaitForSingleObject(original, 1000) != 0:
                    pass
            stamp=kit["native_stamp"](original)
            proc.returncode=win.GetExitCodeProcess(original)
            original.Close()
            preserved={}
            for name,lane in locals().get("lanes",{}).items():
                preserved[name]={"EOF":lane["EOF"],
                    "prefix":ns["record"](HERE/f"{name}.abnormal.raw",bytes(lane["raw"]))}
            ns["document"](HERE/"fixture.abnormal.actual.json",{"state":"UNKNOWN_NO_RETRY","preserved_lanes":preserved,
                           "issue":str(error)[:256],"terminal":stamp,"exit":proc.returncode,"original_closed":True})
            raise
    need(owned_terminal and original.closed and out_writer.closed and out_reader.closed and err_reader.closed,
         "V829_SCOPE_CLOSE")
    final={"state":"PASS_DELAYED_EOF_CUSTODY_COMPONENT_ONLY","original_timeout_state":"UNKNOWN_NO_RETRY",
           "cutoff":stop,"birth":birth,"terminal":end,"exit_code":exit_code,"original_closed":True,
           "both_pipe_readers_closed":True,"test_stdout_writer_closed":True,"tail_meter":tail,"final_lanes":end_rows,
           "tail_duration_seconds":monotonic()-tail_epoch,"terminal_memory":memory,"same_original_start_count":1,
           "formal_R47_starts":0,"protected_writes":0,"automatic_retries":0}
    ns["document"](HERE/"delayed_eof.actual.json",final)
    print(final["state"])


if __name__ == "__main__":
    main()
