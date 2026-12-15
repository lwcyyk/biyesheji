"""Static review of retained bytes and aggregate output reservations.

No file creation, streaming consumer, mutable quota, or archive writer is provided.
"""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
import hashlib


LOSSLESS_CLASSES = ("L01", "L02", "L03", "L04", "L05", "L06")
POOLS = ("inputs", "raw", "metadata", "ZIP", "staging")
STATES = ("ACTIVE", "RETAINED", "FAILED", "TENTATIVE")


@dataclass(frozen=True)
class RawEvidence:
    key: str
    obligation: str
    run_epoch: str
    raw: bytes | None
    complete: bool | None
    declared_sha256: str | None


@dataclass(frozen=True)
class CapacityItem:
    physical_id: str
    pool: str
    byte_count: int | None
    state: str


@dataclass(frozen=True)
class CapacityReview:
    blockers: tuple[str, ...]
    total_bytes: int | None
    total_files: int | None
    write_authorized: bool = False


@dataclass(frozen=True)
class ManifestEntry:
    key: str
    obligation: str
    run_epoch: str
    byte_count: int | None
    sha256: str | None
    evidence_status: str


@dataclass(frozen=True)
class ResultReview:
    axes: tuple[tuple[str, str], ...]
    blockers: tuple[str, ...]
    formal_only_pass: bool = False
    archive_created: bool = False


def capture_stream(
    channel: str,
    raw_prefix: bytes | None,
    *,
    run_epoch: str,
    eof_confirmed: bool | None,
    truncated: bool | None,
    observed_byte_count: int | None,
) -> RawEvidence:
    """Build a view over caller-retained original bytes, including empty evidenced EOF."""
    if channel not in {"stdout", "stderr"} or not run_epoch:
        raise ValueError("unbound raw stream")
    if raw_prefix is None:
        return RawEvidence(channel, "L06", run_epoch, None, None, None)
    if type(raw_prefix) is not bytes:
        raise ValueError("stream view requires binary original bytes")
    complete = (
        eof_confirmed is True and truncated is False and type(observed_byte_count) is int
        and observed_byte_count == len(raw_prefix)
    )
    return RawEvidence(channel, "L06", run_epoch, raw_prefix, complete, hashlib.sha256(raw_prefix).hexdigest())


def reserve_bytes(
    held: tuple[CapacityItem, ...],
    proposed: tuple[CapacityItem, ...],
    *,
    total_byte_cap: int | None,
    total_file_cap: int | None,
    pool_caps: Mapping[str, int | None],
    writers_closed: bool | None,
    inventory_complete: bool | None,
    archive_costs_included: bool | None,
    resource_contract_effective: bool,
) -> CapacityReview:
    """Compute the peak plan across originals, simultaneous versions and failed staging."""
    blockers = ["STATIC_PLAN_ONLY"]
    if resource_contract_effective is not True:
        blockers.append("RESOURCE_CONTRACT_NOT_EFFECTIVE")
    if writers_closed is not True or inventory_complete is not True or archive_costs_included is not True:
        blockers.append("WRITER_INVENTORY_OR_ARCHIVE_BOUND_INCOMPLETE")
    cap_values = (total_byte_cap, total_file_cap, *pool_caps.values())
    caps_known = set(pool_caps) == set(POOLS) and all(type(v) is int and v > 0 for v in cap_values)
    if not caps_known:
        blockers.append("OUTPUT_BOUNDS_UNRESOLVED")
    items = held + proposed
    ids = {item.physical_id for item in items}
    if len(ids) != len(items) or any(not name for name in ids):
        blockers.append("PHYSICAL_ID_INVALID_OR_DUPLICATE")
    if any(
        item.pool not in POOLS or item.state not in STATES
        or type(item.byte_count) is not int or item.byte_count < 0
        for item in items
    ):
        return CapacityReview(tuple(blockers) + ("OBJECT_SIZE_OR_POOL_UNRESOLVED",), None, None)
    usage = Counter()
    for item in items:
        usage[item.pool] += item.byte_count
    total = sum(usage.values())
    if caps_known and (total > total_byte_cap or len(items) > total_file_cap):
        blockers.append("TOTAL_CAP_EXCEEDED_BEFORE_WRITE")
    if caps_known and any(usage[pool] > pool_caps[pool] for pool in POOLS):
        blockers.append("SUBPOOL_CAP_EXCEEDED_BEFORE_WRITE")
    return CapacityReview(tuple(blockers), total, len(items))


def build_manifest(blobs: tuple[RawEvidence, ...], run_epoch: str) -> tuple[ManifestEntry, ...]:
    seen = set()
    rows = []
    for blob in blobs:
        if not blob.key or blob.key in seen or blob.obligation not in LOSSLESS_CLASSES or blob.run_epoch != run_epoch:
            raise ValueError("evidence identity mismatch, duplicate or unknown obligation")
        seen.add(blob.key)
        if blob.raw is None:
            rows.append(ManifestEntry(blob.key, blob.obligation, run_epoch, None, None, "UNKNOWN"))
            continue
        if type(blob.raw) is not bytes:
            raise ValueError("unverified raw byte representation")
        digest = hashlib.sha256(blob.raw).hexdigest()
        if digest != blob.declared_sha256:
            status = "UNKNOWN"
        else:
            status = "PRESENT_COMPLETE" if blob.complete is True else "INCOMPLETE"
        rows.append(ManifestEntry(blob.key, blob.obligation, run_epoch, len(blob.raw), digest, status))
    return tuple(rows)


def commit_result(
    axes: Mapping[str, str],
    raw: tuple[RawEvidence, ...],
    *,
    run_epoch: str,
    required_keys: Mapping[str, str],
    capacity: CapacityReview,
    lossless_inventory_complete: bool | None,
    new_oracle_selected: bool | None,
    formal_execution_effective: bool,
    declared_scope_and_mutants_complete: bool | None,
    actual_independent_review_complete: bool | None,
) -> ResultReview:
    """Review a result and its raw bytes. Any absent/partial required artifact blocks PASS."""
    names = ("execution", "resource", "evidence", "exit")
    view = {name: axes.get(name, "UNKNOWN") for name in names}
    blockers = ["DRAFT_CANNOT_SEAL"] + [reason for reason in capacity.blockers if reason != "STATIC_PLAN_ONLY"]
    expected = {"L01", "L02", "L03", "L04", "L06"}
    if new_oracle_selected is True:
        expected.add("L05")
    actual = {row.key: row for row in build_manifest(raw, run_epoch)}
    if (
        not run_epoch or type(new_oracle_selected) is not bool or lossless_inventory_complete is not True
        or not expected <= set(required_keys.values())
        or required_keys.get("stdout") != "L06" or required_keys.get("stderr") != "L06"
        or any(key not in actual or actual[key].obligation != obligation or actual[key].evidence_status != "PRESENT_COMPLETE"
               for key, obligation in required_keys.items())
    ):
        view["evidence"] = "INCOMPLETE" if raw else "UNKNOWN"
        blockers.append("RAW_REQUIRED_EVIDENCE_NOT_PROVED")
    if set(axes) != set(names) or any(status != "PASS" for status in view.values()):
        blockers.append("FOUR_AXIS_CONJUNCTION_NOT_MET")
    if declared_scope_and_mutants_complete is not True or actual_independent_review_complete is not True:
        blockers.append("FULL_COVERAGE_OR_INDEPENDENT_REVIEW_UNESTABLISHED")
    if formal_execution_effective is not True:
        blockers.append("FO_P3_NOT_EFFECTIVE")
    return ResultReview(tuple(view.items()), tuple(blockers))

