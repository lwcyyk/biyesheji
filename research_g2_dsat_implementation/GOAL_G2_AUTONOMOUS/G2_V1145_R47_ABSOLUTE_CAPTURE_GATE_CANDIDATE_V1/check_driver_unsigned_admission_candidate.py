"""Observe the original protected R47 Driver rejecting its unsigned lock."""

from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from threading import Event, Lock
from types import ModuleType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNTIME = ROOT / "G2_V1078_V973_V998_ACTUAL_SITE_RECEIPTS_JOIN_V1" / "r47_runtime_origin.protected_original_joined.unapproved.json"
LOCK = ROOT.parent / "2026-12-10_r997" / "driver.execution_lock.unapproved.json"
RUNTIME_SHA = "129c8910b2d4970bc537c32fbc9d856bf3c01d80b81d47a98feb60b3490cc65e"
LOCK_SHA = "5711c93e45e4b387d9d7924f87a4ac0527184db5ac51ad2cc5eb162c5571c017"
FIXED = ROOT / "G2_V1073_R47_R997_REUSABLE_FIXED_INPUT_PHYSICAL_BINDING_V1.actual.json"
FIXED_SHA = "4e18a1ac9d15043ee4cc218c905ba87390d236748d7c82650838baff4d0983a5"


def need(value, name):
    if not value:
        raise ValueError(name)


def read_pinned(path, digest):
    body = path.read_bytes()
    need(sha256(body).hexdigest() == digest, "V1145_IMMUTABLE_INPUT")
    return body


def reference(path, body=None):
    if body is None:
        body = path.read_bytes()
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def save(path, body):
    with path.open("xb") as f:
        need(f.write(body) == len(body), "V1145_RECORD_WRITE")
        f.flush()
        os.fsync(f.fileno())
    return reference(path, body)


def document(path, obj):
    return save(path, (json.dumps(obj, ensure_ascii=True, indent=2) + "\n").encode("ascii"))


class LaneCapture:
    BODY_CAP = 16384

    def __init__(self, clock, cutoff_ns):
        self.raw = bytearray()
        self.eof = False
        self.eof_observed_ns = None
        self.read_requests = 0
        self.read_pending = False
        self.clock = clock
        self.cutoff_ns = cutoff_ns
        self.lock = Lock()

    def snapshot(self):
        with self.lock:
            return bytes(self.raw), {
                "EOF": self.eof,
                "eof_observed_ns": self.eof_observed_ns,
                "read_pending": self.read_pending,
                "read_requests": self.read_requests,
            }


def collect(api, handle, capture):
    # Use the same request bound under arbitrary fragmentation.
    for _ in range(capture.BODY_CAP + 1):
        with capture.lock:
            capture.read_requests += 1
            capture.read_pending = True
        try:
            piece = api.read(handle, 1, tail=True)
            observed_ns = None if piece else capture.clock()
        except BaseException:
            with capture.lock:
                capture.read_pending = False
            raise
        with capture.lock:
            capture.read_pending = False
            if not piece:
                capture.eof_observed_ns = observed_ns
                capture.eof = observed_ns < capture.cutoff_ns
                need(capture.eof, "V1145_EOF_AFTER_CUTOFF")
                return
            need(len(piece) == 1, "V1145_UNEXPECTED_BYTE_READ_WIDTH")
            need(len(capture.raw) < capture.BODY_CAP, "V1145_STREAM_BODY_CAP")
            capture.raw.extend(piece)
    raise ValueError("V1145_STREAM_REQUEST_CAP")


def remaining_ns(clock, cutoff_ns):
    remaining = cutoff_ns - clock()
    need(remaining > 0, "V1145_CAPTURE_CUTOFF")
    return remaining


def confirm_readers(futures, clock, cutoff_ns):
    _, pending = wait(futures, timeout=remaining_ns(clock, cutoff_ns) / 1_000_000_000)
    need(not pending, "V1145_STREAM_PENDING_AT_CUTOFF")
    for future in futures:
        future.result()
    remaining_ns(clock, cutoff_ns)


def identity_only(value):
    return {key: value[key] for key in ("identity", "bytes")}


def main():
    need(len(sys.argv) == 2, "V1145_MODE")
    own = read_pinned(Path(__file__), sys.argv[1])
    runtime = json.loads(read_pinned(RUNTIME, RUNTIME_SHA))
    lock = json.loads(read_pinned(LOCK, LOCK_SHA))
    need(runtime["approved"] is False and runtime["execution_authorized"] is False
         and lock["approved"] is False and lock["execution_authorized"] is False
         and lock["approval_response_path"] is None and lock["approval_response_sha256"] is None
         and all(value is None for value in lock["limits"].values()), "V1145_UNSIGNED_ONLY")
    output = Path(lock["output_root"])
    need(not output.exists() and not output.parent.exists(), "V1145_OUTPUT_ALREADY_PRESENT")
    rows = {Path(row["path"]): row for row in runtime["files"]}
    need(len(rows) == len(runtime["files"]) == 152, "V1145_CURRENT_RUNTIME_SET")
    driver, = [path for path in rows if path.name == "test_dsat_runner_poison_classification_r812.py"]
    python, = [path for path in rows if path.name == "python.exe"]
    need(rows[driver]["sha256"] == lock["input_pins"][str(driver)] == runtime["driver_sha256"], "V1145_DRIVER_PIN")
    fixed = {Path(row["path"]): row for row in json.loads(read_pinned(FIXED, FIXED_SHA))["fixed_inputs"].values()}
    admitted_pins = {Path(path): digest for path, digest in lock["input_pins"].items()}
    need(len(admitted_pins) == 8 and all(fixed[path]["sha256"] == digest for path, digest in admitted_pins.items()),
         "V1145_EXACT_DRIVER_FIXED_INPUTS")
    for path in admitted_pins.keys() & rows.keys():
        need(all(rows[path][field] == fixed[path][field] for field in ("identity", "bytes", "sha256")),
             "V1145_FIXED_AND_RUNTIME_ORIGINAL_CONFLICT")
    extra = {path: fixed[path] for path in admitted_pins.keys() - rows.keys()}
    need(len(extra) == 5, "V1145_SEPARATE_FIXED_TEST_DATA")
    sdk_file = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1" / "prepare_protected.py"
    pub = ModuleType("_v1113_pinned_source_support")
    pub.__file__ = str(sdk_file)
    support = read_pinned(sdk_file, "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")
    exec(compile(support, str(sdk_file), "exec"), pub.__dict__)
    sdk, _ = pub.sdk_api()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 1
    limits["R2"].update(work_calls=14000, work_read_bytes=64*1024*1024, tail_calls=36000, tail_read_bytes=2*1024*1024)
    limits["R3"]["handles"] = 256
    limits["R8"].update(work_seconds=12, tail_seconds=6)
    api = sdk.Win32(sdk.new_budget(limits))
    sealed = HERE / "attempt.intent.json"
    need(not sealed.exists(), "V1145_ATTEMPT_ALREADY_SPENT")
    with pub.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
        observed = []
        for path, expected in (rows | extra).items():
            original, current = sdk.hash_and_pin(api, path, expected["sha256"], require_unique_link=expected.get("links", 1) == 1)
            held.enter_context(original)
            need(all(current[k] == expected[k] for k in ("identity", "bytes")), "V1145_SOURCE_ORIGINAL")
            if path in extra:
                protection = api.descriptor(original)
                need(protection["protected"] and protection["sha256"] == expected["descriptor_sha256"] and
                     not api.allowed_mask(protection["raw"], ordinary) & 0xD0156, "V1145_FIXED_INPUT_PROTECTION")
            observed.append((original, identity_only(current)))
        lock_handle, lock_facts = sdk.hash_and_pin(api, LOCK, LOCK_SHA)
        held.enter_context(lock_handle)
        need(len({row["identity"] for _, row in observed}) == len(rows) + len(extra), "V1145_SOURCE_ID_ALIAS")
        lock_before = identity_only(lock_facts)
        intent = document(sealed, {"state": "SINGLE_ORDINARY_DRIVER_REFUSAL_INTENT", "source": reference(Path(__file__), own),
            "ordinary_driver_starts_max": 1, "execution_lock": reference(LOCK), "current_catalogue": reference(RUNTIME),
            "formal_r47_starts": 0, "automatic_retries": 0})
        streams = [api.pipe(child_reads=mode) for mode in (True, False, False)]
        for pair in streams:
            for h in pair:
                held.enter_context(h)
        (in_r, in_w), (out_r, out_w), (err_r, err_w) = streams
        args = ("-I", "-S", "-B", "-u", "-X", "utf8", str(driver), "--execution-lock", str(LOCK))
        process, thread, pid = api.create_process(python, args, [in_r,out_w,err_w], in_r,out_w,err_w, appcontainer=False)
        held.enter_context(process)
        held.enter_context(thread)
        birth = api.fingerprint(process, expected_pid=pid)
        need(birth["image"] == str(python) and birth["exited"] == 0, "V1145_DRIVER_ORIGINAL_PROCESS")
        for h in (in_r,in_w,out_w,err_w):
            h.close()
        pool = ThreadPoolExecutor(max_workers=2)
        clock, cutoff_ns = sdk.moment_ns, api.budget.tail_until_ns
        captures = {lane: LaneCapture(clock, cutoff_ns) for lane in ("stdout", "stderr")}
        reads = (pool.submit(collect, api, out_r, captures["stdout"]),
                 pool.submit(collect, api, err_r, captures["stderr"]))
        terminal = None
        exit_code = None
        first_unknown = None
        try:
            api.budget.charge("ResumeThread_owned_driver_refusal_fixture")
            api.win(api.ResumeThread(thread.value) == 1, "ordinary protected Driver initial resume")
            thread.close()
            wait_ms = min(6000, remaining_ns(clock, cutoff_ns) // 1_000_000)
            need(wait_ms > 0 and api.wait(process, wait_ms, tail=True), "V1145_ORIGINAL_TERMINAL_UNKNOWN")
            terminal = api.terminal_fingerprint(process,birth)
            exit_code = api.exit_code(process)
            remaining_ns(clock, cutoff_ns)
            confirm_readers(reads, clock, cutoff_ns)
        except Exception as error:
            try:
                expired = clock() >= cutoff_ns
            except Exception:
                expired = True
            retained_custody = expired or terminal is None or exit_code is None or not all(task.done() for task in reads)
            partial = {}
            for key, capture in captures.items():
                raw, observed = capture.snapshot()
                partial[key] = save(HERE / (key + ".retained_prefix.raw"), raw) | observed
            first_unknown = document(HERE/"first_unknown.actual.json",{
                "state":"UNKNOWN_NO_RETRY","issue":str(error),"original_process":birth,
                "terminal":terminal,"exit":exit_code,"source_handles_still_held":True,
                "continued_original_custody":retained_custody,"tail_cutoff_ns":cutoff_ns,
                "raw_prefixes":partial,"formal_r47_starts":0})
            if retained_custody:
                Event().wait()
        finally:
            pool.shutdown(wait=False)
        stdout, stdout_info = captures["stdout"].snapshot()
        stderr, stderr_info = captures["stderr"].snapshot()
        for handle, details in observed:
            api.source_end_identity(handle,details)
        api.source_end_identity(lock_handle,lock_before)
        need(not output.exists() and not output.parent.exists(),"V1145_UNSIGNED_OUTPUT_CHANGED")
    need(not api.budget.live_handles and not api.budget.retained,"V1145_HANDLE_CLOSURE")
    last=stderr.strip().splitlines()[-1:]
    expected_stop=(first_unknown is None and stdout_info["EOF"] and stderr_info["EOF"]
                   and exit_code==1 and not stdout and last==[b"AssertionError: INDEPENDENT_EXECUTION_APPROVAL_REQUIRED"])
    result={"state":"PASS_ACTUAL_PROTECTED_DRIVER_UNSIGNED_REFUSAL_ONLY" if expected_stop else "UNKNOWN_NO_RETRY",
            "intent":intent,"actor":actor,"birth":birth,"terminal":terminal,"exit":exit_code,
            "observed_assertion":last[0].decode("utf-8","replace") if last else None,
            "driver_original":rows[driver],"runtime_originals_rechecked_after_terminal":len(rows),
            "separate_protected_fixed_inputs_rechecked_after_terminal":len(extra),
            "execution_lock_rechecked_after_terminal":True,"originals_closed":True,
            "driver_output_path_checked_absent_before_and_after":str(output),
            "stdout":save(HERE/"driver.stdout.raw",stdout)|stdout_info,
            "stderr":save(HERE/"driver.stderr.raw",stderr)|stderr_info,
            "first_unknown":first_unknown,
            "meter":api.budget.snapshot(),"ordinary_driver_fixture_starts":1,"ordinary_attempts_remaining":0,
            "formal_r47_starts":0,"formal_native_starts":0,"formal_native_remaining":1,
            "protected_writes":0,"credential_reads":0,"automatic_retries":0,
            "scope":"Actual frozen Driver main invocation with the existing unsigned lock held through its terminal. No test body, source import beyond admission or output reservation is exercised."}
    print(json.dumps({"state":result["state"],"result":document(HERE/"driver_refusal.actual.json",result)},ensure_ascii=True))
    return 0 if expected_stop else 2


if __name__ == "__main__":
    raise SystemExit(main())
