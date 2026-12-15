"""Static visit accounting. Admission and persistent ledger I/O are outside this draft."""

from dataclasses import dataclass


CHARGE_UNITS = (
    ("F1_BFS", "one debit before a popped state and its monitor"),
    ("F1_REPLAY", "one debit per replay edge plus the final monitor"),
    ("F4_DP", "each win call, including cache hits"),
    ("TRACE_REF", "each concrete trace queue pop"),
    ("INPUT_VALIDATION", "one per state before DP.validate or REF.input_problem as scoped by frozen driver"),
    ("KEY", "one debit per frozen key tuple"),
)
WORK_SCOPES = ("BASELINE", "MUTATION", "REFERENCE", "REPLAY", "VALIDATION", "KEY")
CHARGED_STATES = ("ISSUED", "IN_FLIGHT", "COMPLETED", "FAILED", "UNCERTAIN", "RESERVED")


@dataclass(frozen=True)
class Debit:
    epoch: str
    visit_id: str
    work_scope: str
    unit: str
    ordinal: int
    units: int
    state: str


@dataclass(frozen=True)
class CounterSnapshot:
    epoch: str
    approved_cap: int | None
    charged_units: int | None
    rows: tuple[Debit, ...]
    closed: bool | None
    failure_latched: bool | None


@dataclass(frozen=True)
class DebitReview:
    disposition: str
    possible_total_after_durable_commit: int | None
    preserved_rows: tuple[Debit, ...]
    blockers: tuple[str, ...]
    grant_issued: bool = False
    ledger_changed: bool = False


def _nonnegative_int(value: object) -> bool:
    return type(value) is int and value >= 0


def verify_counter(snapshot: CounterSnapshot, current_epoch: str) -> tuple[str, ...]:
    problems = []
    if not current_epoch or snapshot.epoch != current_epoch:
        problems.append("STALE_OR_MISSING_EPOCH")
    if not _nonnegative_int(snapshot.approved_cap):
        problems.append("VISIT_CAP_UNRESOLVED")
    if not _nonnegative_int(snapshot.charged_units):
        problems.append("COUNTER_UNKNOWN")
    seen = set()
    total = 0
    units = {unit for unit, _ in CHARGE_UNITS}
    for ordinal, row in enumerate(snapshot.rows, 1):
        if (
            row.epoch != current_epoch or type(row.ordinal) is not int or row.ordinal != ordinal
            or not row.visit_id or row.visit_id in seen or row.work_scope not in WORK_SCOPES
            or row.unit not in units or row.state not in CHARGED_STATES
            or type(row.units) is not int or row.units != 1
        ):
            problems.append("CORRUPT_OR_DUPLICATE_DEBIT")
            break
        seen.add(row.visit_id)
        total += row.units
    if total != snapshot.charged_units:
        problems.append("COUNTER_ROW_MISMATCH")
    if _nonnegative_int(snapshot.approved_cap) and total > snapshot.approved_cap:
        problems.append("ACCOUNTING_OVER_CAP")
    return tuple(problems)


def predebit(snapshot: CounterSnapshot, request: Debit, *, current_epoch: str) -> DebitReview:
    """Plan a reservation, with exactly one underlying unit charge per visit identifier."""
    blockers = verify_counter(snapshot, current_epoch)
    if blockers:
        return DebitReview("DENIED", None, snapshot.rows, blockers)
    if snapshot.closed is not False or snapshot.failure_latched is not False:
        return DebitReview("DENIED", None, snapshot.rows, ("CLOSED_LATCHED_OR_UNKNOWN",))
    if any(row.visit_id == request.visit_id for row in snapshot.rows):
        return DebitReview("DENIED", None, snapshot.rows, ("DUPLICATE_VISIT_ID_NO_REGRANT",))
    extended = snapshot.rows + (request,)
    if (
        request.epoch != current_epoch or request.state != "RESERVED"
        or type(request.units) is not int or request.units != 1
        or snapshot.charged_units is None or snapshot.approved_cap is None
    ):
        return DebitReview("DENIED", None, snapshot.rows, ("INVALID_OR_UNBOUND_RESERVATION",))
    total = snapshot.charged_units + request.units
    hypothetical = CounterSnapshot(current_epoch, snapshot.approved_cap, total, extended, False, False)
    blockers = verify_counter(hypothetical, current_epoch)
    if blockers:
        return DebitReview("DENIED", None, snapshot.rows, blockers)
    return DebitReview("STATIC_PLAN_ONLY", total, snapshot.rows, (
        "DURABLE_PREDEBIT_REQUIRED_BEFORE_WORK", "ATOMIC_LATCH_AND_GRANT_REQUIRED",
    ))


def seal(snapshot: CounterSnapshot, current_epoch: str) -> DebitReview:
    """Describe seal prerequisites; failures and uncertain in-flight costs remain in the prefix."""
    blockers = verify_counter(snapshot, current_epoch)
    if snapshot.closed is not True:
        blockers += ("ADMISSION_CLOSE_MUST_BE_CONFIRMED",)
    return DebitReview(
        "UNKNOWN" if blockers else "SEAL_PLAN_ONLY",
        None, snapshot.rows, blockers + ("NO_PERSISTENT_SEAL_CREATED",),
    )

