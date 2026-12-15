"""CC02 Policy-only custody and recovery sequence for a qualified Windows host.

The source-authoring approval supplies no runtime authority. A separately
qualified in-process host must supply authenticated decisions, physical
handles, resource guards and independent observations. This module has no
standalone runtime configuration or acceptance of approvals from CLI input.
"""
from __future__ import annotations

import hashlib
import json
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Mapping, Protocol


ARCHIVE_ROOT_IDENTITY = "ea66413a66410931cb4d1b00000007000000000000000000"
PROFILE_SHA256 = "8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895"
MAX_METADATA_BYTES = 4096
POLICY_BYTES = 7
POLICY_READ_LIMIT = 8


@dataclass(frozen=True)
class Case:
    name: str
    policy_path: str
    source_identity: str
    policy_sha256: str


CASES = {
    "CASE_A": Case(
        "CASE_A", "seed/CASE_A.json", "ea66413a6641093133451b00000002000000000000000000",
        "e313adcae40818c4a48a6f5a32c7ab937365ffb0962282a5bf1a629f8d456b63",
    ),
    "CASE_B": Case(
        "CASE_B", "seed/CASE_B.json", "ea66413a6641093134451b00000002000000000000000000",
        "9d80fd5b8b1e66e0eb1a8f15644749bbdcb6304691b9d3de20aa4010cdac2bc1",
    ),
}


@dataclass(frozen=True)
class ApprovedAttempt:
    """Verified by the host against independent authority and exact runtime sources."""

    case: str
    attempt_id: str
    grant: bytes
    contract_sha256: str
    driver_sha256: str
    supervisor_sha256: str
    interpreter_file_identity: str
    clock_domain: str
    resource_limits: Mapping[str, object]
    metadata_reserved_bytes: int
    archive_identity: str = ARCHIVE_ROOT_IDENTITY


@dataclass(frozen=True)
class PhysicalRead:
    file_identity: str
    raw: bytes
    selected_ns: int
    reader_closed: bool


@dataclass(frozen=True)
class StagedPolicy:
    file_identity: str
    durable: bool
    writer_terminated: bool
    all_write_capabilities_closed: bool


@dataclass(frozen=True)
class PublishedPolicy:
    file_identity: str
    source_name_absent: bool
    not_replaced: bool
    directory_sync_confirmed: bool
    retention_protected: bool


@dataclass(frozen=True)
class DurableRecord:
    raw_readback: bytes
    confirmed_ns: int
    exclusive_create_confirmed: bool
    sync_confirmed: bool


@dataclass(frozen=True)
class LaunchApproval:
    """An authenticated independent, post-Commit decision, not the Grant."""

    raw: bytes
    scope_sha256: str
    approved: bool
    runs: int
    automatic_reruns: int
    received_ns: int
    until_ns: int
    clock_domain: str


@dataclass(frozen=True)
class ChildChannels:
    """Exact allowlisted child handles, verified and duplicated by the host."""

    archive_identity: str
    policy_read: int
    control_read: int
    report_write: int


@dataclass(frozen=True)
class ChildIdentity:
    pid: int
    created_filetime: int
    image_file_identity: str
    actual_driver_sha256: str


@dataclass(frozen=True)
class ReadChannel:
    wire: bytes
    eof_confirmed: bool


@dataclass(frozen=True)
class ChildResult:
    """Original streams and the independent interpretation of the actual child."""

    stdout: bytes
    stderr: bytes
    exit_code: int | None
    same_process_terminal_confirmed: bool
    stdout_eof: bool
    stderr_eof: bool
    owned_resources_closed: bool
    original_refusal_line: int | None
    refusal: str | None
    approval_state: str
    writer_entered: bool
    job_entered: bool


@dataclass(frozen=True)
class RecoveryResult:
    attempt_id: str
    archive_identity: str
    original: bytes
    child: ChildResult
    confirmed_stages: tuple[str, ...]


class RunningChild(Protocol):
    """An owned child retained by the host through terminal observation."""

    def verify_before_resume(self) -> ChildIdentity:
        """Verify actual restricted token, source, job-free startup and handle allowlist."""

    def resume_once(self) -> None:
        """Resume only the verified suspended child and confirm prior suspend count one."""

    def send_control_once(self, framed: bytes, *, close: bool) -> None:
        """Bound the actual write. A short/unknown write stops the attempt."""

    def receive_read_ack(self, maximum_wire_bytes: int) -> ReadChannel:
        """Bound requested bytes, preserve raw prefix and observe independent EOF."""

    def collect_result(self) -> ChildResult:
        """Observe original streams and terminal state, then close owned resources."""


class ApprovedHost(Protocol):
    """Provisioned separately. These operations require actual Windows evidence.

    Every method either performs its named checks and confirms its effect, or
    raises while retaining the observed prefix. No unknown effect is replayed.
    The adapter must use the approved no-replace, physical identity and
    same-handle methods; paths and boolean fields alone confer no authority.
    """

    def authorize_attempt(self, case: Case) -> ApprovedAttempt:
        """Authenticate the real Grant, fixed scope, exact sources and all R1–R8 limits."""

    def hold_attempt(self, attempt: ApprovedAttempt) -> AbstractContextManager[None]:
        """Hold the trusted exclusive Attempt boundary and check slots before any read."""

    def admit(self, attempt: ApprovedAttempt, action: str, *, requested_bytes: int = 0) -> int:
        """Check live authority, source and quotas, reserve cost and return the same-domain time."""

    def capture_policy(self, attempt: ApprovedAttempt, case: Case, limit: int) -> PhysicalRead:
        """Obtain only the approved Policy object's bytes using the bounded actual handle."""

    def stage_policy(self, attempt: ApprovedAttempt, raw: bytes) -> StagedPolicy:
        """Write once, synchronize and observe actual writer and all write handles closing."""

    def publish_policy(self, attempt: ApprovedAttempt, source: StagedPolicy) -> PublishedPolicy:
        """Use approved same-volume no-replace publication and durable directory evidence."""

    def read_publication(self, attempt: ApprovedAttempt, target: PublishedPolicy, limit: int) -> PhysicalRead:
        """Verify and read the released protected object through a fresh read-only handle."""

    def persist_once(self, attempt: ApprovedAttempt, name: str, raw: bytes) -> DurableRecord:
        """Use an exclusive protected slot; synchronize and independently verify readback.

        In particular, launch_handoff must be a durable one-use claim that
        remains unavailable after an acknowledged or uncertain consumption.
        """

    def approve_launch(self, attempt: ApprovedAttempt, scope: bytes, maximum_bytes: int) -> LaunchApproval:
        """Obtain the bounded authentic decision and verify exact scope and reception time."""

    def child_channels(
        self, attempt: ApprovedAttempt, target: PublishedPolicy,
    ) -> AbstractContextManager[ChildChannels]:
        """Provide an independently positioned read-only object and restricted pipe ends.

        The control read handle may serve as the child's stdin. The report
        write handle must be separate from stdout and stderr.
        """

    def create_suspended(
        self, attempt: ApprovedAttempt, channels: ChildChannels, driver_args: tuple[str, ...],
    ) -> AbstractContextManager[RunningChild]:
        """Create only the approved P and guarantee ownership reporting on every exit path."""

    def recover_original(self, attempt: ApprovedAttempt, target: PublishedPolicy, limit: int) -> PhysicalRead:
        """Verify the real protected Grant, Manifest and Commit, then reread the original."""


class Refusal(RuntimeError):
    """A check disproved an admission or acceptance condition."""


class AttemptStopped(RuntimeError):
    def __init__(self, status: str, confirmed_stages: tuple[str, ...], reason: str):
        super().__init__(reason)
        self.status = status
        self.confirmed_stages = confirmed_stages


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise Refusal(reason)


def canonical(value: dict) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("ascii") + b"\n"


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def is_hex(value: object, width: int) -> bool:
    return (type(value) is str and len(value) == width and
            all(ch in "0123456789abcdef" for ch in value))


def is_uint(value: object, limit: int) -> bool:
    return type(value) is int and 0 <= value <= limit


def parse_time(value: object) -> int:
    require(type(value) is str and 1 <= len(value) <= 20 and value.isascii() and
            value.isdecimal() and str(int(value)) == value, "CC02_GRANT_CLOCK_FORMAT")
    moment = int(value)
    require(is_uint(moment, 0xffffffffffffffff), "CC02_GRANT_CLOCK_RANGE")
    return moment


def frame(value: dict, max_body: int) -> bytes:
    body = canonical(value)
    require(0 < len(body) <= max_body, "CC02_FRAME_LIMIT")
    return len(body).to_bytes(4, "little") + body


class Supervisor:
    """One admitted attempt. Wire formats and durable records follow R63."""

    def __init__(self, host: ApprovedHost, case: Case, plan: ApprovedAttempt):
        self.host = host
        self.case = case
        self.plan = plan
        self.stages: list[str] = []
        require(plan.case == case.name and is_hex(plan.attempt_id, 32) and
                is_hex(plan.contract_sha256, 64) and is_hex(plan.driver_sha256, 64) and
                is_hex(plan.supervisor_sha256, 64) and is_hex(plan.interpreter_file_identity, 48) and
                is_hex(plan.archive_identity, 48) and
                type(plan.clock_domain) is str and bool(plan.clock_domain), "CC02_SCOPE_BINDING")
        require(set(plan.resource_limits) == {f"R{i}" for i in range(1, 9)} and
                all(limit is not None for limit in plan.resource_limits.values()), "CC02_RESOURCES_REQUIRED")
        require(type(plan.grant) is bytes and 0 < len(plan.grant) <= 1066, "CC02_GRANT_SIZE")
        self.grant = json.loads(plan.grant)
        fields = {"record", "attempt_id", "issuer", "custodian", "launcher", "directory_file_identity",
                  "source_sha256", "profile_sha256", "policy_path", "approval_path",
                  "from_ns", "until_ns", "access", "raw_limit", "metadata_limit", "launch_authority"}
        require(type(self.grant) is dict and set(self.grant) == fields and canonical(self.grant) == plan.grant,
                "CC02_GRANT_CANONICAL")
        require(self.grant["record"] == "bootstrap_grant_v1" and
                self.grant["attempt_id"] == plan.attempt_id and
                self.grant["directory_file_identity"] == plan.archive_identity and
                self.grant["source_sha256"] == plan.driver_sha256 and
                self.grant["profile_sha256"] == PROFILE_SHA256 and
                self.grant["policy_path"] == case.policy_path and self.grant["approval_path"] is None and
                self.grant["access"] == "POLICY_ONLY" and self.grant["launch_authority"] is False and
                type(self.grant["raw_limit"]) is int and self.grant["raw_limit"] == POLICY_BYTES and
                all(is_hex(self.grant[key], 32) for key in ("issuer", "custodian", "launcher")),
                "CC02_GRANT_SCOPE")
        self.from_ns = parse_time(self.grant["from_ns"])
        self.until_ns = parse_time(self.grant["until_ns"])
        require(self.from_ns < self.until_ns, "CC02_GRANT_WINDOW")
        self.metadata_limit = self.grant["metadata_limit"]
        require(is_uint(self.metadata_limit, MAX_METADATA_BYTES) and self.metadata_limit > 0 and
                is_uint(plan.metadata_reserved_bytes, self.metadata_limit), "CC02_METADATA_LIMIT")
        self.metadata_used = plan.metadata_reserved_bytes
        self.charge_metadata(plan.grant)
        self.grant_sha256 = sha256(plan.grant)

    def admit(self, action: str, requested_bytes: int = 0, *, launch_until: int | None = None) -> int:
        now = self.host.admit(self.plan, action, requested_bytes=requested_bytes)
        require(is_uint(now, 0xffffffffffffffff) and self.from_ns <= now < self.until_ns and
                (launch_until is None or now < launch_until), "CC02_AUTHORIZATION_WINDOW")
        return now

    def charge_metadata(self, raw: bytes) -> None:
        require(self.metadata_used + len(raw) <= self.metadata_limit, "CC02_METADATA_CAPACITY")
        self.metadata_used += len(raw)

    def persist(self, name: str, raw: bytes, *, launch_until: int | None = None) -> DurableRecord:
        self.charge_metadata(raw)
        started = self.admit(name, len(raw), launch_until=launch_until)
        receipt = self.host.persist_once(self.plan, name, raw)
        until = self.until_ns if launch_until is None else min(self.until_ns, launch_until)
        if (receipt.exclusive_create_confirmed is not True or receipt.sync_confirmed is not True or
                receipt.raw_readback != raw or not is_uint(receipt.confirmed_ns, 0xffffffffffffffff) or
                not started <= receipt.confirmed_ns < until):
            raise AttemptStopped("UNKNOWN", tuple(self.stages), f"CC02_DURABLE_{name.upper()}")
        self.stages.append(name)
        return receipt

    def check_read(self, observed: PhysicalRead, identity: str) -> bytes:
        require(observed.reader_closed is True and observed.file_identity == identity and
                type(observed.raw) is bytes and len(observed.raw) == POLICY_BYTES and
                sha256(observed.raw) == self.case.policy_sha256, "CC02_PHYSICAL_READ")
        return observed.raw

    def preserve(self) -> tuple[PublishedPolicy, bytes, bytes, DurableRecord]:
        self.admit("capture_policy", POLICY_READ_LIMIT)
        original = self.host.capture_policy(self.plan, self.case, POLICY_READ_LIMIT)
        raw = self.check_read(original, self.case.source_identity)
        require(is_uint(original.selected_ns, 0xffffffffffffffff) and
                self.from_ns <= original.selected_ns < self.until_ns, "CC02_CAPTURE_CLOCK")
        self.stages.append("policy_captured")
        self.admit("stage_policy", len(raw))
        staged = self.host.stage_policy(self.plan, raw)
        if (not is_hex(staged.file_identity, 48) or
                staged.file_identity[:16] != self.plan.archive_identity[:16] or
                staged.file_identity == original.file_identity or
                staged.durable is not True or staged.writer_terminated is not True or
                staged.all_write_capabilities_closed is not True):
            raise AttemptStopped("UNKNOWN", tuple(self.stages), "CC02_STAGING_OR_WRITER_UNCONFIRMED")
        self.stages.append("staging_closed")
        self.admit("publish_policy")
        target = self.host.publish_policy(self.plan, staged)
        if (target.file_identity != staged.file_identity or target.source_name_absent is not True or
                target.not_replaced is not True or target.directory_sync_confirmed is not True or
                target.retention_protected is not True):
            raise AttemptStopped("UNKNOWN", tuple(self.stages), "CC02_PUBLICATION_UNCONFIRMED")
        self.stages.append("published")
        self.admit("read_publication", POLICY_READ_LIMIT)
        require(self.check_read(self.host.read_publication(self.plan, target, POLICY_READ_LIMIT),
                                target.file_identity) == raw, "CC02_PUBLICATION_READBACK")
        manifest = canonical({"record": "raw_manifest_v1", "role": "POLICY",
                              "attempt_id": self.plan.attempt_id, "encoding": "OPAQUE_BYTES",
                              "source_file_identity": original.file_identity,
                              "archive_file_identity": target.file_identity, "bytes": len(raw),
                              "selected_ns": str(original.selected_ns), "exact_sha256": sha256(raw)})
        self.persist("manifest", manifest)
        commit = canonical({"record": "raw_commit_v1", "role": "POLICY", "attempt_id": self.plan.attempt_id,
                            "grant_sha256": self.grant_sha256, "manifest_sha256": sha256(manifest)})
        committed = self.persist("commit", commit)
        return target, raw, commit, committed

    def observe_p(
        self, target: PublishedPolicy, original: bytes, commit: bytes, committed: DurableRecord,
    ) -> ChildResult:
        launch_scope = canonical({"record": "cc02_post_commit_launch_scope_v1", "case": self.case.name,
                                  "attempt_id": self.plan.attempt_id, "contract_sha256": self.plan.contract_sha256,
                                  "grant_sha256": self.grant_sha256, "policy_commit_sha256": sha256(commit),
                                  "commit_confirmed_ns": str(committed.confirmed_ns), "run_id": None,
                                  "runs": 1, "automatic_reruns": 0})
        approval_limit = self.metadata_limit - self.metadata_used
        require(approval_limit > 0, "CC02_LAUNCH_APPROVAL_CAPACITY")
        self.admit("read_independent_launch_approval", approval_limit)
        approval = self.host.approve_launch(self.plan, launch_scope, approval_limit)
        now = self.admit("verify_launch_approval")
        require(type(approval.raw) is bytes and 0 < len(approval.raw) <= approval_limit and approval.approved is True and
                type(approval.runs) is int and approval.runs == 1 and
                type(approval.automatic_reruns) is int and approval.automatic_reruns == 0 and
                approval.scope_sha256 == sha256(launch_scope) and approval.clock_domain == self.plan.clock_domain and
                is_uint(approval.received_ns, 0xffffffffffffffff) and
                is_uint(approval.until_ns, 0xffffffffffffffff) and
                committed.confirmed_ns < approval.received_ns <= now < approval.until_ns,
                "CC02_INDEPENDENT_LAUNCH_APPROVAL")
        self.charge_metadata(approval.raw)
        handoff = canonical({"record": "launch_handoff_v1", "attempt_id": self.plan.attempt_id,
                             "run_id": None, "policy_commit_sha256": sha256(commit),
                             "launch_approval_sha256": sha256(approval.raw),
                             "grant_sha256": self.grant_sha256, "one_use_consumed": True})
        self.persist("launch_handoff", handoff, launch_until=approval.until_ns)

        # Only fields already known before CreateProcess can be committed in argv.
        prelaunch = {"kind": "cc02_early_handoff_v1", "role": "POLICY",
                     "attempt_id": self.plan.attempt_id,
                     "challenge": hashlib.sha256(handoff).hexdigest()[:32],
                     "grant_sha256": self.grant_sha256, "policy_commit_sha256": sha256(commit),
                     "scope_sha256": approval.scope_sha256, "profile_sha256": PROFILE_SHA256,
                     "volume_serial": target.file_identity[:16], "file_id": target.file_identity[16:],
                     "policy_sha256": sha256(original), "expected_raw_bytes": POLICY_BYTES,
                     "first_read_max_bytes": POLICY_READ_LIMIT}
        self.admit("prepare_read_only_channels", launch_until=approval.until_ns)
        with self.host.child_channels(self.plan, target) as channels:
            handles = (channels.policy_read, channels.control_read, channels.report_write)
            require(channels.archive_identity == target.file_identity and len(set(handles)) == 3 and
                    all(type(h) is int and h > 0 for h in handles), "CC02_READ_ONLY_CHANNEL_BINDING")
            args = ("--role", "P", "--cc02-case", self.case.name,
                    "--cc02-binding", sha256(canonical(prelaunch)),
                    "--cc02-policy-handle", str(channels.policy_read),
                    "--cc02-control-handle", str(channels.control_read),
                    "--cc02-report-handle", str(channels.report_write))
            self.admit("create_suspended_p", launch_until=approval.until_ns)
            with self.host.create_suspended(self.plan, channels, args) as child:
                self.admit("verify_suspended_p", launch_until=approval.until_ns)
                child_id = child.verify_before_resume()
                require(is_uint(child_id.pid, 0xffffffff) and child_id.pid > 0 and
                        is_uint(child_id.created_filetime, 0xffffffffffffffff) and child_id.created_filetime > 0 and
                        child_id.image_file_identity == self.plan.interpreter_file_identity and
                        child_id.actual_driver_sha256 == self.plan.driver_sha256, "CC02_ACTUAL_CHILD_IDENTITY")
                launch_ack = canonical({"record": "launch_ack_v1", "attempt_id": self.plan.attempt_id,
                                        "handoff_sha256": sha256(handoff), "pid": child_id.pid,
                                        "creation_ticks": str(child_id.created_filetime),
                                        "image_file_identity": child_id.image_file_identity})
                self.persist("launch_ack", launch_ack, launch_until=approval.until_ns)
                bootstrap = prelaunch | {"pid": child_id.pid, "created_filetime": child_id.created_filetime,
                                         "launch_ack_sha256": sha256(launch_ack)}
                wire = frame(bootstrap, 837)
                self.persist("bootstrap", wire, launch_until=approval.until_ns)
                self.admit("resume_p_once", launch_until=approval.until_ns)
                child.resume_once()
                self.stages.append("p_resumed")
                self.admit("send_bootstrap", len(wire), launch_until=approval.until_ns)
                child.send_control_once(wire, close=False)

                read_ack = {key: bootstrap[key] for key in (
                    "role", "attempt_id", "challenge", "launch_ack_sha256", "policy_commit_sha256",
                    "pid", "created_filetime",
                )}
                read_ack.update(kind="cc02_early_policy_read_v1", raw_bytes=len(original),
                                raw_hex=original.hex(), raw_sha256=sha256(original))
                self.admit("receive_read_ack_and_eof", 508, launch_until=approval.until_ns)
                from_child = child.receive_read_ack(508)
                require(from_child.eof_confirmed is True and type(from_child.wire) is bytes and
                        from_child.wire == frame(read_ack, 503),
                        "CC02_ACTUAL_READ_ACK_OR_EOF")
                self.persist("read_ack_wire", from_child.wire, launch_until=approval.until_ns)
                permit = frame({"kind": "cc02_early_parse_decision_v1",
                                "attempt_id": self.plan.attempt_id, "challenge": prelaunch["challenge"],
                                "read_frame_sha256": sha256(from_child.wire), "decision": "ALLOW_PARSE"}, 247)
                self.persist("allow_parse", permit, launch_until=approval.until_ns)
                self.admit("send_allow_parse_and_close", len(permit), launch_until=approval.until_ns)
                child.send_control_once(permit, close=True)
                self.admit("collect_p_result")
                result = child.collect_result()
        if not all(value is True for value in (result.same_process_terminal_confirmed, result.stdout_eof,
                                                result.stderr_eof, result.owned_resources_closed)):
            raise AttemptStopped("UNKNOWN", tuple(self.stages), "CC02_TERMINAL_EVIDENCE_INCOMPLETE")
        require(type(result.exit_code) is int and result.exit_code == 1 and
                result.original_refusal_line == 191 and result.refusal == "RESOURCE_LIMIT_NOT_APPROVED" and
                result.approval_state == "UNREAD" and result.writer_entered is False and
                result.job_entered is False and type(result.stdout) is bytes and type(result.stderr) is bytes,
                "CC02_WRONG_REFUSAL_OR_EVIDENCE")
        self.stages.append("p_result_confirmed")
        return result


def run_case(case_name: str, host: ApprovedHost | None = None) -> RecoveryResult:
    """Execute one authorized case via the real integration, with no retry."""
    require(host is not None and case_name in CASES, "CC02_QUALIFIED_HOST_AND_CASE_REQUIRED")
    case = CASES[case_name]
    scope = Supervisor(host, case, host.authorize_attempt(case))
    try:
        scope.admit("hold_attempt")
        with host.hold_attempt(scope.plan):
            target, raw, commit, committed = scope.preserve()
            child = scope.observe_p(target, raw, commit, committed)
            scope.admit("independent_recovery", POLICY_READ_LIMIT)
            recovered = scope.check_read(host.recover_original(scope.plan, target, POLICY_READ_LIMIT),
                                         target.file_identity)
            require(recovered == raw, "CC02_RECOVERED_BYTES_DIFFER")
            scope.stages.append("independent_recovery_confirmed")
        return RecoveryResult(scope.plan.attempt_id, target.file_identity, recovered, child, tuple(scope.stages))
    except AttemptStopped:
        raise
    except Refusal as error:
        raise AttemptStopped("INCOMPLETE", tuple(scope.stages), str(error)) from error
    except Exception as error:
        raise AttemptStopped("UNKNOWN", tuple(scope.stages), type(error).__name__) from error


if __name__ == "__main__":
    raise SystemExit("CC02_QUALIFIED_IN_PROCESS_HOST_REQUIRED")
