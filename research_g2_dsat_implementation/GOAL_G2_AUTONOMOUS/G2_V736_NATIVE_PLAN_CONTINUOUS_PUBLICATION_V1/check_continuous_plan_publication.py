"""Check real Windows sharing and custody in a temporary same-volume directory."""

import _winapi as win
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
import tempfile
from types import ModuleType


HERE = Path(__file__).resolve().parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def attempt(action):
    try:
        result = action()
    except OSError as error:
        return error.winerror
    else:
        result.close()
        return 0


def load_sdk():
    source = SDK.read_bytes()
    need(sha256(source).hexdigest() == SDK_SHA, "FIXTURE_SDK_SHA")
    module = ModuleType("_v736_sdk")
    module.__file__ = str(SDK)
    sys.modules[module.__name__] = module
    exec(compile(source, str(SDK), "exec"), module.__dict__)
    return module


class TraceOpens:
    """Check exactly the live handles during each mode change."""

    def __init__(self, api, path, *, wrong_identity=False):
        self.api, self.path = api, path
        self.budget = api.budget
        self.opens = []
        self.events = {}
        self.wrong_identity = wrong_identity

    def __getattr__(self, name):
        return getattr(self.api, name)

    def open(self, path, access, **options):
        stage = len(self.opens)
        need(path == self.path, "FIXTURE_PATH")
        if stage == 1:
            need(not self.opens[0].closed and options["share"] == 3, "FIXTURE_WRITER_HELD_AT_BRIDGE")
            self.events["read_share_1_before_writer_close"] = attempt(lambda: self.api.open(path, 0x80020080, share=1))
        if stage == 2:
            need(self.opens[0].closed and not self.opens[1].closed and options["share"] == 1,
                 "FIXTURE_BRIDGE_HELD_AT_LEASE")
            self.events["delete_access_during_writer_to_reader_gap"] = attempt(lambda: self.api.open(path, 0x10000, share=7))
            self.events["bridge_held_when_final_read_opened"] = True
        raw = self.api.open(path, access, **options)
        self.opens.append(raw)
        return raw

    def identity(self, handle, path, **options):
        current = self.api.identity(handle, path, **options)
        if self.wrong_identity and len(self.opens) == 3 and handle is self.opens[2]:
            return {**current, "identity": "0" * 48}
        return current


def duplicate_counterexample(path):
    owner = win.GetCurrentProcess()
    writer = win.CreateFile(str(path), 0xc0000000, 1, 0, 1, 0, 0)
    try:
        need(win.WriteFile(writer, b"x") == (1, 0), "FIXTURE_WIN32_WRITE")
        narrow = win.DuplicateHandle(owner, writer, owner, 0x120089, False, 0)
    finally:
        win.CloseHandle(writer)
    try:
        try:
            consumer = win.CreateFile(str(path), 0x80000000, 1, 0, 3, 0, 0)
        except OSError as error:
            need(error.winerror == 32, "FIXTURE_DUPLICATE_SHARING_RESULT")
        else:
            win.CloseHandle(consumer)
            raise ValueError("FIXTURE_DUPLICATE_UNEXPECTED_COMPATIBILITY")
    finally:
        win.CloseHandle(narrow)
    reader = win.CreateFile(str(path), 0x80000000, 1, 0, 3, 0, 0)
    win.CloseHandle(reader)
    return {"while_narrow_duplicate_live": 32, "after_duplicate_close": 0}


def observe_success(sdk, api, handoff_type, directory):
    path = directory / "ordinary-maximum-plan.bin"
    trace = TraceOpens(api, path)
    publication = handoff_type(sdk, trace, path, None)
    body = bytes(range(256)) * 512
    deadline = api.budget.work_until_ns
    before = api.budget.snapshot()
    lease, reference = publication.publish(body, deadline)
    try:
        need(trace.events == {"read_share_1_before_writer_close": 32,
                              "delete_access_during_writer_to_reader_gap": 32,
                              "bridge_held_when_final_read_opened": True}, "FIXTURE_WINDOW_SHARING")
        need(publication.writer.closed and publication.bridge.closed and not lease.closed, "FIXTURE_CLOSURE_ORDER")
        after_handoff = api.budget.snapshot()
        with api.open(path, 0x80020080, share=1) as consuming:
            proof = api.identity(consuming, path)
            need(proof == api.identity(lease, path), "FIXTURE_READER_OBJECT")
            need(proof["identity"] == reference["identity"] and proof["bytes"] == len(body), "FIXTURE_PUBLISHED_OBJECT")
            digest = sha256()
            for offset in range(0, len(body), 16384):
                block = api.read(lease, 16384)
                need(len(block) == 16384, "FIXTURE_READ_WIDTH")
                digest.update(block)
            need(api.read(lease, 1) == b"" and digest.hexdigest() == reference["sha256"] == sha256(body).hexdigest(),
                 "FIXTURE_PAYLOAD_EOF_OR_SHA")
            api.source_end_identity(lease, proof)
    finally:
        lease.close()
    needed = ("calls", "read_requests", "write_requests", "created_files")
    return {"bytes": reference["bytes"], "identity": reference["identity"], "sha256": reference["sha256"],
            "consumer_open_returned": True, "continuous_sharing_control": trace.events,
            "same_lease_eof": True, "lease_closed": lease.closed,
            "meter_before_caller_readback_with_two_negative_open_probes":
                {field: after_handoff[field] - before[field] for field in needed}}


def observe_failure(sdk, api, handoff_type, directory):
    present = directory / "occupied.bin"
    present.write_bytes(b"keep")
    unknown = handoff_type(sdk, api, present, None)
    try:
        unknown.publish(b"replace", api.budget.work_until_ns)
    except OSError as error:
        need(error.winerror in (80, 183) and present.read_bytes() == b"keep", "FIXTURE_CREATE_NEW_REFUSAL")
        denied = error.winerror
    else:
        raise ValueError("FIXTURE_OVERWRITE")
    try:
        unknown.publish(b"replace", api.budget.work_until_ns)
    except ValueError as error:
        need(str(error) == "PLAN_PUBLICATION_ALREADY_SPENT", "FIXTURE_ONE_ATTEMPT")
    else:
        raise ValueError("FIXTURE_UNAUTHORIZED_SECOND_PUBLICATION")

    path = directory / "mismatch.bin"
    adapter = TraceOpens(api, path, wrong_identity=True)
    publisher = handoff_type(sdk, adapter, path, None)
    retained = {}
    try:
        publisher.publish(b"body", api.budget.work_until_ns)
    except ValueError as error:
        need(str(error) == "PLAN_PUBLICATION_LEASE_OBJECT" and publisher.writer.closed and not publisher.bridge.closed
             and not publisher.lease.closed and publisher.state == "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY",
             "FIXTURE_MISMATCH_CUSTODY")
        retained = {"issue": str(error), "controller_state": publisher.state, "bridge_and_lease_held": True}
    else:
        raise ValueError("FIXTURE_UNEXPECTED_HANDOFF")
    finally:
        for handle in (publisher.lease, publisher.bridge, publisher.writer):
            if handle is not None and not handle.closed:
                handle.close(tail=True)
    return {"existing_file_winerror": denied, "existing_bytes_preserved": True,
            "second_attempt_refused": True, "identity_mismatch_model_over_actual_handles": retained}


if __name__ == "__main__":
    sdk = load_sdk()
    api = sdk.Win32(sdk.new_budget(sdk.default_limits()))
    assembly = runpy.run_path(str(HERE / "continuous_plan_publication.py"))
    handoff = assembly["FileWriteHandoff"]
    with tempfile.TemporaryDirectory(prefix="v736-sharing-", dir=HERE) as scratch:
        directory = Path(scratch)
        before_code_case = duplicate_counterexample(directory / "duplicate.bin")
        successful = observe_success(sdk, api, handoff, directory)
        failures = observe_failure(sdk, api, handoff, directory)
    need(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_OPEN_HANDLES")
    record = {"state": "PASS_ORDINARY_CONTINUOUS_FILE_HANDOFF_ONLY", "duplicate_counterexample": before_code_case,
              "success": successful, "first_failures": failures, "sdk_fixture_total": api.budget.snapshot(),
              "protected_writes": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
              "formal_protected_publication": "NOT_RUN"}
    print(json.dumps(record, ensure_ascii=False, indent=2))
