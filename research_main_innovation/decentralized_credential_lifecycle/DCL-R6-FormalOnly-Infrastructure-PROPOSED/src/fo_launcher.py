"""Static supervisor qualification and lifecycle interfaces.

All methods return review information. There is no system or process backend.
"""

from collections.abc import Mapping
from dataclasses import dataclass


PROCESS_ROLES = ("parent", "worker", "collector", "outer_verifier")
PER_ROLE_LIMITS = ("as_bytes", "memory_bytes", "cpu_seconds", "wall_seconds", "tasks", "fd_count")
TREE_LIMITS = ("tree_memory_bytes", "tree_cpu_seconds", "tree_tasks", "tree_fd_count", "tree_wall_seconds")
STOP_TERMS = (
    "fault_to_detect", "dispatch", "manager_scheduling", "signal_delivery",
    "kernel_wait_or_uninterruptible_io", "reap", "evidence_flush_and_final_check",
)


@dataclass(frozen=True)
class ProcessIdentity:
    boot_id: str
    run_epoch: str
    pid: int
    uid: int
    start_ticks: int
    cgroup: str
    cgroup_device: int
    cgroup_inode: int
    unit: str
    invocation_id: str


@dataclass(frozen=True)
class ExitObservation:
    identity: ProcessIdentity
    independent_observer: str
    kernel_receipt_sha256: str | None
    reaped: bool | None
    cgroup_populated: bool | None
    surviving_pids: tuple[int, ...] | None
    terminal_status: str | None


@dataclass(frozen=True)
class Review:
    action: str
    status: str
    blockers: tuple[str, ...]
    qualification_granted: bool = False
    execution_authorized: bool = False


def _bound(value: object) -> bool:
    return type(value) is int and value > 0


def _identity_complete(value: ProcessIdentity) -> bool:
    return (
        bool(value.boot_id and value.run_epoch and value.unit and value.invocation_id)
        and value.cgroup.startswith("/") and value.cgroup != "/" and ".." not in value.cgroup.split("/")
        and _bound(value.pid) and _bound(value.uid) and _bound(value.start_ticks)
        and _bound(value.cgroup_inode) and type(value.cgroup_device) is int and value.cgroup_device >= 0
    )


def qualify_limits(
    tree: Mapping[str, int | None],
    roles: Mapping[str, Mapping[str, int | None]],
    stop_terms: Mapping[str, int | None],
    *,
    effective_resource_contract: bool,
    authoritative_external_qualification: str | None,
    max_restarts: int | None,
    stop_close_window_seconds: int | None,
) -> Review:
    missing = ["DRAFT_STATIC_ONLY"]
    if not all(_bound(tree.get(k)) for k in TREE_LIMITS):
        missing.append("TREE_LIMITS_UNRESOLVED")
    if set(roles) != set(PROCESS_ROLES) or any(
        not _bound(roles.get(role, {}).get(key)) for role in PROCESS_ROLES for key in PER_ROLE_LIMITS
    ):
        missing.append("ROLE_AND_OUTER_COSTS_UNRESOLVED")
    terms_known = set(stop_terms) == set(STOP_TERMS) and all(type(v) is int and v >= 0 for v in stop_terms.values())
    if not terms_known or not _bound(stop_close_window_seconds):
        missing.append("STOP_LATENCY_UNRESOLVED")
    elif sum(stop_terms.values()) > stop_close_window_seconds:
        missing.append("STOP_BOUND_EXCEEDS_CLOSE_WINDOW")
    if effective_resource_contract is not True or not authoritative_external_qualification:
        missing.append("FO_P2_AND_INDEPENDENT_QUALIFICATION_REQUIRED")
    if type(max_restarts) is not int or max_restarts != 0:
        missing.append("RESTART_POLICY_MUST_BE_ZERO")
    return Review("qualify_limits", "NOT_OBTAINED", tuple(missing))


def start_once(
    identity: ProcessIdentity | None,
    qualified: Review,
    *,
    slot_consumed: bool | None,
    formal_execution_receipt: str | None,
) -> Review:
    blockers = ["DRAFT_HAS_NO_START_BACKEND"]
    if identity is None or not _identity_complete(identity):
        blockers.append("PRESTART_IDENTITY_NOT_BOUND")
    if qualified.qualification_granted is not True:
        blockers.append("EXTERNAL_RESOURCE_QUALIFICATION_REQUIRED")
    if slot_consumed is not False:
        blockers.append("SLOT_ALREADY_CONSUMED_OR_UNKNOWN")
    if not formal_execution_receipt:
        blockers.append("FO_P3_REQUIRED")
    return Review("start_once", "DENIED", tuple(blockers))


def stop_and_reap(expected: ProcessIdentity, observed: ExitObservation | None) -> Review:
    """Validate the shape of held evidence; no signal, reaping, or exit claim is emitted."""
    if observed is None or not _identity_complete(expected) or expected != observed.identity:
        return Review("stop_and_reap", "UNKNOWN", ("BOUND_EXIT_OBSERVATION_MISSING",))
    digest = observed.kernel_receipt_sha256
    if (
        observed.independent_observer not in {"PID1_AND_OUTER_VERIFIER", "INDEPENDENT_KERNEL_EXIT_OBSERVER"}
        or digest is None or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest)
        or observed.reaped is not True or observed.cgroup_populated is not False
        or observed.surviving_pids != () or observed.terminal_status not in {"EXITED", "SIGNALED"}
    ):
        return Review("stop_and_reap", "UNKNOWN", ("INDEPENDENT_WHOLE_TREE_EXIT_UNESTABLISHED",))
    return Review("stop_and_reap", "RECEIPT_SHAPE_ONLY", ("AUTHENTICITY_AND_STOP_BOUND_REQUIRE_QUALIFICATION",))

