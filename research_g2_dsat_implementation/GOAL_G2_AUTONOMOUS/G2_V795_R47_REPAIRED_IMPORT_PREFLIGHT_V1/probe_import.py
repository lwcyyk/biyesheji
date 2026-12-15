"""Check the repaired imports on the pinned ordinary interpreter without running a fixture."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OLD = ROOT / "G2_V794_R47_NORMAL_ARCHIVE_ORDINARY_FIXTURE_V1"
REPAIR = OLD / "check_normal_archive_deferred_import.py"
REPAIR_SIZE = 12809
REPAIR_SHA = "19ba28c380f148573409231b559fcd9c62d5a9aa633d16578dc888a2f089cb71"
PROCESS_KIT = ROOT / "G2_V764_R47_SOURCE_ONLY_RUNTIME_CHECK_V1/run_once.py"
PROCESS_SHA = "177440e6ecb3f2b4209f0ceb7c7b35aad3d958f335271964048335b47bdfbfe8"


CHILD = """
from hashlib import sha256
import json
from pathlib import Path
import sys

assert sys.version_info[:3] == (3, 12, 14) and sys.flags.isolated and sys.flags.no_site
assert sys.dont_write_bytecode and sys.flags.utf8_mode
assert sys.stdin.buffer.read(1) == b'X' and sys.stdin.buffer.read(1) == b''
file = Path(sys.argv[1])
length, digest = int(sys.argv[2]), sys.argv[3]
with file.open('rb', buffering=0) as source:
    raw = source.read(length + 1)
assert len(raw) == length and sha256(raw).hexdigest() == digest
module = {'__name__':'_v795_import_only', '__file__':str(file)}
exec(compile(raw, str(file), 'exec', dont_inherit=True), module)
assert 'concurrent' not in sys.modules and 'ThreadPoolExecutor' not in module
writer, writer_defs = module['definitions']('writer')
reader, reader_defs = module['definitions']('reader')
api = module['PipeAPI']()
assert not api.calls and not module['RUN'].exists()
assert callable(writer_defs['OutputController']) and callable(reader_defs['verify_success'])
assert callable(reader_defs['verify_failure'])
print(json.dumps({'state':'PASS_REPAIRED_CP312_IMPORT_ONLY','repair_sha256':digest,
                  'writer_sha256':sha256(writer).hexdigest(),'reader_sha256':sha256(reader).hexdigest(),
                  'runtime_version':sys.version.split()[0],'writer_calls':0,'role_starts':0},sort_keys=True),flush=True)
"""


def need(condition, issue):
    if not condition:
        raise ValueError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def exact(stream, size, expected):
    raw = stream.read(size + 1)
    need(len(raw) == size and digest(raw) == expected, "V795_EXACT_SOURCE")
    return raw


def record(path, raw):
    with path.open("xb", buffering=0) as output:
        need(output.write(raw) == len(raw), "V795_SHORT_ARCHIVE")
        os.fsync(output.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": digest(raw)}


def doc(path, value):
    return record(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def lane(stream, cap):
    raw = stream.read(cap + 1)
    return raw, len(raw) <= cap and stream.read(1) == b""


def main():
    prior_ledger = json.loads((ROOT / "G2_V794_PARTIAL_LEDGER_V1.json").read_bytes())
    need(prior_ledger["state"] == "COMMITTED", "V795_OLD_TERMINAL_NOT_COMMITTED")
    ref = prior_ledger["acceptance"]
    with Path(ref["path"]).open("rb", buffering=0) as source:
        prior = json.loads(exact(source, ref["bytes"], ref["sha256"]))
    need(prior["fixture_attempts"]["remaining"] == 0 and prior["actual_stop"]["R792_candidate_code_executed"] is False and
         prior["source_repair_only"]["candidate"]["sha256"] == REPAIR_SHA and
         not (OLD / "fixture_output").exists(), "V795_OLD_ATTEMPT_SCOPE")
    with PROCESS_KIT.open("rb", buffering=0) as source:
        body = exact(source, 5945, PROCESS_SHA)
    kit = {"__name__": "_v795_process_kit", "__file__": str(PROCESS_KIT)}
    exec(compile(body, str(PROCESS_KIT), "exec", dont_inherit=True), kit)
    runtime = kit["PYTHON"]
    hold_read = kit["hold_read"]
    intent = HERE / "probe.intent.json"
    need(not intent.exists(), "V795_PROBE_ALREADY_SPENT")
    with hold_read(runtime) as image, hold_read(runtime.with_name("python312._pth")) as profile, hold_read(REPAIR) as fixture:
        exact(image, 107312, kit["EXE_SHA"])
        exact(profile, 11, kit["PROFILE_SHA"])
        exact(fixture, REPAIR_SIZE, REPAIR_SHA)
        slot = doc(intent, {"scope": "ORDINARY_CP312_IMPORT_ONLY", "process_max": 1, "automatic_retries": 0,
                            "formal_starts": 0, "repair_sha256": REPAIR_SHA})
        argv = [str(runtime), "-I", "-S", "-B", "-u", "-X", "utf8", "-c", CHILD, str(REPAIR), str(REPAIR_SIZE), REPAIR_SHA]
        proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                close_fds=True, cwd=HERE, creationflags=subprocess.DETACHED_PROCESS,
                                env={"SystemRoot": r"C:\Windows", "WINDIR": r"C:\Windows"})
        original = int(proc._handle)
        birth, executable = kit["native_stamp"](original), kit["native_image"](original)
        with ThreadPoolExecutor(max_workers=2) as workers:
            out = workers.submit(lane, proc.stdout, 2048)
            err = workers.submit(lane, proc.stderr, 8192)
            released = False
            try:
                if birth["exited"] == "0" and birth["pid"] == proc.pid and executable == runtime:
                    released = proc.stdin.write(b"X") == 1
                    proc.stdin.flush()
            except BrokenPipeError:
                released = False
            finally:
                proc.stdin.close()
            delayed = False
            while True:
                try:
                    code = proc.wait(10)
                    break
                except subprocess.TimeoutExpired:
                    if not delayed:
                        doc(HERE / "probe.wait_overrun.json", {"birth": birth, "state": "LIVE_ORIGINAL_RETAINED"})
                    delayed = True
            terminal = kit["native_stamp"](original)
            proc._handle.Close()
            try:
                (stdout, out_eof), (stderr, err_eof) = out.result(4), err.result(4)
            except (OSError, ValueError, TimeoutError) as error:
                doc(HERE / "probe.unknown.json", {"birth": birth, "terminal": terminal, "exit": code,
                                                  "state": "UNKNOWN_NO_RETRY", "issue": str(error)[:256]})
                raise
            finally:
                proc.stdout.close()
                proc.stderr.close()
    observation = {"birth": birth, "terminal": terminal, "image": str(executable), "exit_code": code,
                   "original_close_returned": True, "stdout_EOF": out_eof, "stderr_EOF": err_eof, "release_returned": released,
                   "delayed": delayed, "intent": slot, "stdout": record(HERE / "probe.stdout.raw", stdout),
                   "stderr": record(HERE / "probe.stderr.raw", stderr)}
    terminal_ref = doc(HERE / "probe.terminal.actual.json", observation)
    need(released and executable == runtime and birth["pid"] == terminal["pid"] and birth["created"] == terminal["created"] and
         int(terminal["exited"]) > 0 and out_eof and err_eof and not delayed and code == 0 and not stderr,
         "V795_IMPORT_PROBE_TERMINAL")
    outcome = json.loads(stdout)
    need(outcome["state"] == "PASS_REPAIRED_CP312_IMPORT_ONLY" and outcome["repair_sha256"] == REPAIR_SHA and
         outcome["writer_calls"] == outcome["role_starts"] == 0 and not (OLD / "fixture_output").exists(), "V795_IMPORT_RESULT")
    doc(HERE / "probe.actual.json", {"terminal": terminal_ref, "outcome": outcome, "formal_starts": 0,
                                    "ordinary_import_processes": 1, "V794_fixture_reruns": 0})
    print("PASS_REPAIRED_CP312_IMPORT_ONLY")


if __name__ == "__main__":
    main()
