"""Observe the original protected R47 Driver rejecting its unsigned lock."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from threading import Event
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
    need(sha256(body).hexdigest() == digest, "V1113_IMMUTABLE_INPUT")
    return body


def reference(path, body=None):
    if body is None:
        body = path.read_bytes()
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def save(path, body):
    with path.open("xb") as f:
        need(f.write(body) == len(body), "V1113_RECORD_WRITE")
        f.flush()
        os.fsync(f.fileno())
    return reference(path, body)


def document(path, obj):
    return save(path, (json.dumps(obj, ensure_ascii=True, indent=2) + "\n").encode("ascii"))


class LaneCapture:
    BODY_CAP = 16384

    def __init__(self):
        self.raw = bytearray()
        self.eof = False
        self.read_requests = 0


def collect(api, handle, capture):
    # A successful one-byte request cannot leave a partial body uncounted.
    # Reserve one additional request to distinguish exactly full from oversize.
    for _ in range(capture.BODY_CAP + 1):
        capture.read_requests += 1
        piece = api.read(handle, 1, tail=True)
        if not piece:
            capture.eof = True
            return
        need(len(piece) == 1, "V1113_UNEXPECTED_BYTE_READ_WIDTH")
        need(len(capture.raw) < capture.BODY_CAP, "V1113_STREAM_BODY_CAP")
        capture.raw.extend(piece)
    raise ValueError("V1113_STREAM_REQUEST_CAP")


def identity_only(value):
    return {key: value[key] for key in ("identity", "bytes")}


def main():
    need(len(sys.argv) == 2, "V1113_MODE")
    own = read_pinned(Path(__file__), sys.argv[1])
    runtime = json.loads(read_pinned(RUNTIME, RUNTIME_SHA))
    lock = json.loads(read_pinned(LOCK, LOCK_SHA))
    need(runtime["approved"] is False and runtime["execution_authorized"] is False
         and lock["approved"] is False and lock["execution_authorized"] is False
         and lock["approval_response_path"] is None and lock["approval_response_sha256"] is None
         and all(value is None for value in lock["limits"].values()), "V1113_UNSIGNED_ONLY")
    output = Path(lock["output_root"])
    need(not output.exists() and not output.parent.exists(), "V1113_OUTPUT_ALREADY_PRESENT")
    rows = {Path(row["path"]): row for row in runtime["files"]}
    need(len(rows) == len(runtime["files"]) == 152, "V1113_CURRENT_RUNTIME_SET")
    driver, = [path for path in rows if path.name == "test_dsat_runner_poison_classification_r812.py"]
    python, = [path for path in rows if path.name == "python.exe"]
    need(rows[driver]["sha256"] == lock["input_pins"][str(driver)] == runtime["driver_sha256"], "V1113_DRIVER_PIN")
    fixed = {Path(row["path"]): row for row in json.loads(read_pinned(FIXED, FIXED_SHA))["fixed_inputs"].values()}
    admitted_pins = {Path(path): digest for path, digest in lock["input_pins"].items()}
    need(len(admitted_pins) == 8 and all(fixed[path]["sha256"] == digest for path, digest in admitted_pins.items()),
         "V1113_EXACT_DRIVER_FIXED_INPUTS")
    for path in admitted_pins.keys() & rows.keys():
        need(all(rows[path][field] == fixed[path][field] for field in ("identity", "bytes", "sha256")),
             "V1113_FIXED_AND_RUNTIME_ORIGINAL_CONFLICT")
    extra = {path: fixed[path] for path in admitted_pins.keys() - rows.keys()}
    need(len(extra) == 5, "V1113_SEPARATE_FIXED_TEST_DATA")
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
    need(not sealed.exists(), "V1113_ATTEMPT_ALREADY_SPENT")
    with pub.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
        observed = []
        for path, expected in (rows | extra).items():
            original, current = sdk.hash_and_pin(api, path, expected["sha256"], require_unique_link=expected.get("links", 1) == 1)
            held.enter_context(original)
            need(all(current[k] == expected[k] for k in ("identity", "bytes")), "V1113_SOURCE_ORIGINAL")
            if path in extra:
                protection = api.descriptor(original)
                need(protection["protected"] and protection["sha256"] == expected["descriptor_sha256"] and
                     not api.allowed_mask(protection["raw"], ordinary) & 0xD0156, "V1113_FIXED_INPUT_PROTECTION")
            observed.append((original, identity_only(current)))
        lock_handle, lock_facts = sdk.hash_and_pin(api, LOCK, LOCK_SHA)
        held.enter_context(lock_handle)
        need(len({row["identity"] for _, row in observed}) == len(rows) + len(extra), "V1113_SOURCE_ID_ALIAS")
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
        need(birth["image"] == str(python) and birth["exited"] == 0, "V1113_DRIVER_ORIGINAL_PROCESS")
        for h in (in_r,in_w,out_w,err_w):
            h.close()
        pool = ThreadPoolExecutor(max_workers=2)
        captures = {lane: LaneCapture() for lane in ("stdout", "stderr")}
        reads = (pool.submit(collect, api, out_r, captures["stdout"]),
                 pool.submit(collect, api, err_r, captures["stderr"]))
        terminal = None
        exit_code = None
        first_unknown = None
        try:
            api.budget.charge("ResumeThread_owned_driver_refusal_fixture")
            api.win(api.ResumeThread(thread.value) == 1, "ordinary protected Driver initial resume")
            thread.close()
            need(api.wait(process,6000,tail=True), "V1113_ORIGINAL_TERMINAL_UNKNOWN")
            terminal = api.terminal_fingerprint(process,birth)
            exit_code = api.exit_code(process)
            for task in reads:
                task.result(timeout=3)
        except Exception as error:
            closed_readers = all(task.done() for task in reads)
            retained_custody = terminal is None or exit_code is None or not closed_readers
            partial = {key: save(HERE / (key + ".retained_prefix.raw"), bytes(capture.raw)) |
                       {"EOF": capture.eof, "read_requests": capture.read_requests}
                       for key, capture in captures.items()}
            first_unknown = document(HERE/"first_unknown.actual.json",{
                "state":"UNKNOWN_NO_RETRY","issue":str(error),"original_process":birth,
                "terminal":terminal,"exit":exit_code,"source_handles_still_held":True,
                "continued_original_custody":retained_custody,"raw_prefixes":partial,"formal_r47_starts":0})
            if retained_custody:
                Event().wait()
        finally:
            pool.shutdown(wait=False)
        stdout, stderr = (bytes(captures[key].raw) for key in ("stdout","stderr"))
        for handle, details in observed:
            api.source_end_identity(handle,details)
        api.source_end_identity(lock_handle,lock_before)
        need(not output.exists() and not output.parent.exists(),"V1113_UNSIGNED_OUTPUT_CHANGED")
    need(not api.budget.live_handles and not api.budget.retained,"V1113_HANDLE_CLOSURE")
    last=stderr.strip().splitlines()[-1:]
    expected_stop=(first_unknown is None and all(capture.eof for capture in captures.values())
                   and exit_code==1 and not stdout and last==[b"AssertionError: INDEPENDENT_EXECUTION_APPROVAL_REQUIRED"])
    result={"state":"PASS_ACTUAL_PROTECTED_DRIVER_UNSIGNED_REFUSAL_ONLY" if expected_stop else "UNKNOWN_NO_RETRY",
            "intent":intent,"actor":actor,"birth":birth,"terminal":terminal,"exit":exit_code,
            "observed_assertion":last[0].decode("utf-8","replace") if last else None,
            "driver_original":rows[driver],"runtime_originals_rechecked_after_terminal":len(rows),
            "separate_protected_fixed_inputs_rechecked_after_terminal":len(extra),
            "execution_lock_rechecked_after_terminal":True,"originals_closed":True,
            "driver_output_path_checked_absent_before_and_after":str(output),
            "stdout":save(HERE/"driver.stdout.raw",stdout)|{"EOF":captures["stdout"].eof,"read_requests":captures["stdout"].read_requests},
            "stderr":save(HERE/"driver.stderr.raw",stderr)|{"EOF":captures["stderr"].eof,"read_requests":captures["stderr"].read_requests},
            "first_unknown":first_unknown,
            "meter":api.budget.snapshot(),"ordinary_driver_fixture_starts":1,"ordinary_attempts_remaining":0,
            "formal_r47_starts":0,"formal_native_starts":0,"formal_native_remaining":1,
            "protected_writes":0,"credential_reads":0,"automatic_retries":0,
            "scope":"Actual frozen Driver main invocation with the existing unsigned lock held through its terminal. No test body, source import beyond admission or output reservation is exercised."}
    print(json.dumps({"state":result["state"],"result":document(HERE/"driver_refusal.actual.json",result)},ensure_ascii=True))
    return 0 if expected_stop else 2


if __name__ == "__main__":
    raise SystemExit(main())
