"""Bind observed control-peer facts to an already approved manager plan."""

from hashlib import sha256
import json
from pathlib import Path


PLAN_CAP = 131072
RESOURCE_FIELDS = {f"R{i}" for i in range(1, 9)}
CAPSULE_FIELDS = {
    "schema", "observer_limits", "authority_birth", "authority_limits",
    "terminal_timeout_ms", "authority_endpoint",
}


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def unique_members(members):
    value = dict(members)
    require(len(value) == len(members), "LATE_PLAN_DUPLICATE_MEMBER")
    return value


OWNER_FIELDS = ("instances", "work_calls", "tail_calls", "work_read_bytes", "tail_read_bytes", "write_bytes", "starts")


def observer_owner_row(limits):
    if type(limits) is not dict or type(limits.get("R2")) is not dict:
        raise ValueError("NATIVE_OBSERVER_R2_TABLE_REQUIRED")
    owners = limits["R2"].get("owners")
    if type(owners) is not dict or type(owners.get("observer")) is not dict:
        raise ValueError("NATIVE_OBSERVER_OWNER_REQUIRED")
    observer = owners["observer"]
    if any(type(observer.get(key)) is not int or observer[key] < 0 for key in OWNER_FIELDS) or observer["instances"] == 0:
        raise ValueError("NATIVE_OBSERVER_OWNER_LIMIT_REQUIRED")
    return observer


def observer_reservation_proof(joint_limits, observer_limits):
    """Compare supplied allocations without approving either table."""
    reserved = observer_owner_row(joint_limits)
    local = observer_owner_row(observer_limits)
    remaining = {key: reserved[key] - local[key] for key in OWNER_FIELDS}
    exceeded = {key: -available for key, available in remaining.items() if available < 0}
    return {"reservation_satisfied": not exceeded, "remaining_by_dimension": remaining,
            "exceeded_by_dimension": exceeded}


def require_observer_reservation(plan, formal):
    proof = observer_reservation_proof(plan.get("manager_limits"), formal["observer_limits"])
    require(proof["reservation_satisfied"], "LATE_PLAN_OBSERVER_OWNER_EXCEEDS_RESERVATION")


MANAGER_TRANSPORT_OWNER = "manager_transport"
MANAGER_BOOTSTRAP_FIXED_READ_REQUESTS = 187150
MANAGER_BOOTSTRAP_CALLS = 6


def require_manager_transport_reservation(limits):
    r2 = limits["R2"]
    owners = r2["owners"]
    row = owners.get(MANAGER_TRANSPORT_OWNER)
    require(type(row) is dict and row.get("instances") == 1 and row.get("starts") == 0,
            "LATE_PLAN_MANAGER_TRANSPORT_OWNER_REQUIRED")
    require(all(type(owner) is dict and all(type(owner.get(key)) is int and owner[key] >= 0 for key in OWNER_FIELDS)
                and owner["instances"] > 0 for owner in owners.values()), "LATE_PLAN_R2_OWNER_SHAPE")
    for metric in ("work_calls", "tail_calls", "work_read_bytes", "tail_read_bytes", "write_bytes"):
        cap = limits["R6"]["write_bytes"] if metric == "write_bytes" else r2[metric]
        require(type(cap) is int and sum(owner["instances"] * owner[metric] for owner in owners.values()) <= cap,
                "LATE_PLAN_JOINT_TRANSPORT_RESERVATION")
    return row


def local_retention(limits):
    r7 = limits.get("R7") if isinstance(limits, dict) else None
    width = r7.get("retained_bytes") if isinstance(r7, dict) else None
    if type(width) is not int or width < 0:
        raise ValueError("NATIVE_BH_OWNER_LIMIT_REQUIRED")
    return width


def retention_proof(capacity, fixed_slots, manager_limits, observer_limits):
    """Use cumulative physical retention for one attempt, including failure reserves."""
    if type(capacity) is not int or capacity <= 0:
        raise ValueError("NATIVE_BH_CAPACITY_REQUIRED")
    if not isinstance(fixed_slots, dict) or any(
        type(name) is not str or not name or type(width) is not int or width < 0
        for name, width in fixed_slots.items()
    ):
        raise ValueError("NATIVE_BH_FIXED_SLOT_REQUIRED")
    if len({name.casefold() for name in fixed_slots}) != len(fixed_slots):
        raise ValueError("NATIVE_BH_FIXED_SLOT_DUPLICATE")
    owners = {
        "manager": local_retention(manager_limits),
        "observer": local_retention(observer_limits),
    }
    fixed = sum(fixed_slots.values())
    reserved = fixed + sum(owners.values())
    return {
        "capacity_bytes": capacity,
        "fixed_reservation_bytes": fixed,
        "local_reservation_bytes": owners,
        "total_reservation_bytes": reserved,
        "remaining_bytes": capacity - reserved,
        "reservation_satisfied": reserved <= capacity,
    }


def require_retention(capacity, fixed_slots, manager_limits, observer_limits):
    proof = retention_proof(capacity, fixed_slots, manager_limits, observer_limits)
    if not proof["reservation_satisfied"]:
        raise ValueError("NATIVE_BH_JOINT_CAPACITY")
    return proof

BH_NONLOCAL_GROUPS = {
    "native_chain_receipts", "issuer_raw_and_trace", "keeper_raw",
    "precommit_documents", "independent_start_document", "authority_and_outer_records",
}


def require_native_joint_bh(approved_r7, manager_limits, observer_limits):
    """Consume the R7 row in the already authenticated base-plan bytes."""
    require(type(approved_r7) is dict and set(approved_r7) == {"joint_retained_bytes", "nonlocal_retained_bytes"},
            "LATE_PLAN_BH_APPROVED_ROW_REQUIRED")
    nonlocal_groups = approved_r7["nonlocal_retained_bytes"]
    require(type(nonlocal_groups) is dict and set(nonlocal_groups) == BH_NONLOCAL_GROUPS,
            "LATE_PLAN_BH_NONLOCAL_RESERVATION_REQUIRED")
    outer = nonlocal_groups["authority_and_outer_records"]
    require(type(outer) is int and outer >= AUTHORITY_AND_MANAGER_KNOWN_OUTER_RESERVE,
            "LATE_PLAN_KNOWN_AUTHORITY_AND_MANAGER_OUTER_RESERVE")
    return require_retention(approved_r7["joint_retained_bytes"], nonlocal_groups, manager_limits, observer_limits)


def named_capacity_proof(limit, owner_bytes, windows):
    """Use established owner bounds and windows; do not infer process lifetimes."""
    if type(limit) is not int or limit <= 0:
        raise ValueError("NATIVE_NAMED_LIMIT_REQUIRED")
    if (type(owner_bytes) is not dict or not owner_bytes or
            any(type(owner) is not str or not owner or type(bound) is not int or bound <= 0
                for owner, bound in owner_bytes.items())):
        raise ValueError("NATIVE_NAMED_OWNER_BOUNDS_REQUIRED")
    if type(windows) is not dict or not windows:
        raise ValueError("NATIVE_NAMED_WINDOWS_REQUIRED")

    planned = set(owner_bytes)
    covered = set()
    totals = {}
    for name, members in windows.items():
        if (type(name) is not str or not name or type(members) is not dict or not members
                or not members.keys() <= planned
                or any(type(instances) is not int or instances <= 0 for instances in members.values())):
            raise ValueError("NATIVE_NAMED_WINDOW_MEMBERS")
        covered.update(members)
        totals[name] = sum(owner_bytes[owner] * instances for owner, instances in members.items())
    if covered != planned:
        raise ValueError("NATIVE_NAMED_OWNER_WINDOW_MISSING")

    required = max(totals.values())
    return {"capacity_satisfied": required <= limit, "named_bytes_limit": limit,
            "required_named_bytes": required, "remaining_named_bytes": limit - required,
            "named_bytes_by_window": totals}

# Current build only. Reserve the four disjoint retained source views.
ACTIVE_BUILD_HASHES = {'S': '4f3c2a087b89130ac4998b9549aa999b596680c227da923dc3e175b5e57904ba', 'ROOT': '838476bddce40b7d10a02bf129c00aa934e52291bcf0c37c084a463fb6fbfdf5', 'Entry': '87d6071e2bf1de8a1c7dc9f3254bfb4997a8c77428d8e3ffcba33a4f827ca47f', 'issuer': 'e23a9ff316fdd86d8959ac0b13b9669299efc5408d2659fb7ef9239a637472a1', 'P': '7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63'}
ACTIVE_RESERVATION_FLOORS = {'S': 2201888, 'ROOT': 2209215, 'Entry': 2234152, 'issuer': 2378602, 'P': 4197170, 'H_s': 4197170, 'L_s': 4197170, 'W_s': 4197170}


def require_active_named_window(candidate, named):
    """Keep distinct per-process reservations together at the live worker barrier."""
    rows = candidate.get("protected_role_objects")
    require(type(rows) is list and all(type(row) is dict and type(row.get("role")) is str for row in rows),
            "NATIVE_ACTIVE_ROLE_BINDINGS")
    selected = {row["role"]: row for row in rows}
    require(len(selected) == len(rows) and all(selected.get(key, {}).get("sha256") == expected
            for key, expected in ACTIVE_BUILD_HASHES.items()), "NATIVE_ACTIVE_BUILD_BINDING")
    limits = named["owner_bytes"]
    require(all(type(limits.get(key)) is int and limits[key] >= width
                for key, width in ACTIVE_RESERVATION_FLOORS.items()), "NATIVE_ACTIVE_ROLE_BYTES")
    required = set(ACTIVE_RESERVATION_FLOORS) | {"manager", "observer", "authority"}
    require(any(required <= members.keys() for members in named["windows"].values()),
            "NATIVE_ACTIVE_BARRIER_WINDOW")


def require_positive_named_capacity(candidate, selected):
    named = candidate.get("native_named_data")
    require(type(named) is dict and set(named) == {"owner_bytes", "windows"},
            "POSITIVE_MANAGER_NAMED_PLAN_REQUIRED")
    limits = selected.get("R3")
    require(type(limits) is dict, "NATIVE_NAMED_LIMIT_REQUIRED")
    proof = named_capacity_proof(limits.get("named_bytes"), named["owner_bytes"], named["windows"])
    registration_owners = {"manager", "observer", "authority"}
    require(any(registration_owners <= members.keys() for members in named["windows"].values()),
            "POSITIVE_MANAGER_NAMED_REGISTRATION_WINDOW")
    require(proof["capacity_satisfied"], "POSITIVE_MANAGER_NAMED_JOINT_CAPACITY")
    require_active_named_window(candidate, named)
    return proof

NATIVE_CURRENT_ROLE_R3_FLOORS = {'issuer': 2378602, 'Entry': 2234152, 'ROOT': 2209215, 'S': 2201888}

def require_current_native_named_reservation(plan):
    proof = require_positive_named_capacity(plan, plan["manager_limits"])
    named = plan["native_named_data"]
    owner_bytes = named["owner_bytes"]
    require(all(type(owner_bytes.get(role)) is int and owner_bytes[role] >= floor
                for role, floor in NATIVE_CURRENT_ROLE_R3_FLOORS.items()),
            "LATE_PLAN_NATIVE_R3_ROLE_FLOOR")
    require(any(NATIVE_CURRENT_ROLE_R3_FLOORS.keys() <= members.keys()
                for members in named["windows"].values()), "LATE_PLAN_NATIVE_R3_RELEASE_WINDOW")
    return proof


def require_native_receive_horizon(offsets, approved_r8):
    """Check the independently bounded receive-ready interval relative to the common epoch."""
    readiness = approved_r8.get("receive_ready_ms") if type(approved_r8) is dict else None
    phases = ("commit", "approval")
    require(type(offsets) is dict and type(readiness) is dict and set(readiness) == set(phases),
            "LATE_PLAN_R8_RECEIVE_WINDOW_REQUIRED")
    horizons = {}
    for phase in phases:
        interval = readiness[phase]
        require(type(interval) is dict and set(interval) == {"earliest", "latest"},
                "LATE_PLAN_R8_READY_SHAPE")
        earliest, latest = interval["earliest"], interval["latest"]
        cutoff = offsets.get(phase + "_until_ms")
        polls = offsets.get(phase + "_poll_cycles")
        cadence = offsets.get(phase + "_poll_interval_ms")
        require(all(type(value) is int for value in (earliest, latest, cutoff, polls, cadence)) and
                0 <= earliest <= latest < cutoff and 2 <= polls <= 128 and 1 <= cadence <= 1000,
                "LATE_PLAN_R8_RECEIVE_INTERVAL")
        span = (polls - 1) * cadence
        require(cutoff - earliest <= span, "LATE_PLAN_R8_RECEIVE_POLL_HORIZON")
        horizons[phase] = {"ready_earliest_ms": earliest, "ready_latest_ms": latest,
                           "cutoff_ms": cutoff, "poll_horizon_ms": span}
    return horizons


# Exact V1058 result/UNKNOWN producer cap; retention is charged before a write.
MANAGER_RAW_STREAM_RESERVE = 32768 + 8192
MANAGER_TERMINAL_RECORD_CAP = 512 * 1024
# AuthorityReceiptSeal permits two records of 32768 each. The outer must
# separately retain the Manager result stream. Its successful result has
# passed the file producer cap, plus at most one byte for CRLF translation.
AUTHORITY_AND_MANAGER_KNOWN_OUTER_RESERVE = 2 * 32768 + MANAGER_TERMINAL_RECORD_CAP + 1


# Optional protocol for this pair of sources. Older plans keep independent slots.
ORDERED_TERMINAL_PROFILE = "g2-manager-ordered-terminal-v1"
ORDERED_TERMINAL_CAP = 524288
POST_RESULT_UNKNOWN_CAP = 269


def ordered_terminal_mode(candidate):
    if "r7_manager_terminal_accounting" not in candidate:
        return False
    selector = candidate["r7_manager_terminal_accounting"]
    maximum = candidate.get("r7_manager_unknown_reserve_bytes")
    require(type(selector) is str and selector == ORDERED_TERMINAL_PROFILE,
            "TERMINAL_ACCOUNTING_PROFILE_REQUIRED")
    require(type(maximum) is int and maximum == ORDERED_TERMINAL_CAP,
            "TERMINAL_EARLY_UNKNOWN_CAP")
    return True

ORDERED_MANAGER_SHA256 = '0b988e0b38cec6007e3f937c83395c5ab816f9417f7ac7382bb130350541627c'

def manager_ordinary_reserve(plan):
    if ordered_terminal_mode(plan):
        require(MANAGER_TERMINAL_RECORD_CAP == ORDERED_TERMINAL_CAP, "TERMINAL_CAP_BINDING")
        require(plan.get("r7_ordered_manager_sha256") == ORDERED_MANAGER_SHA256,
                "TERMINAL_MANAGER_SOURCE_BINDING")
        return POST_RESULT_UNKNOWN_CAP
    return plan["r7_manager_unknown_reserve_bytes"]


def require_manager_receipt_reservation(plan):
    """Reserve the current result and the independently claimable UNKNOWN file."""
    limits = plan["manager_limits"]
    retained = local_retention(limits)
    unknown = plan.get("r7_manager_unknown_reserve_bytes")
    require(type(unknown) is int and MANAGER_TERMINAL_RECORD_CAP <= unknown <= retained,
            "LATE_PLAN_MANAGER_UNKNOWN_RECEIPT_RESERVE")
    ordinary_floor = MANAGER_RAW_STREAM_RESERVE + MANAGER_TERMINAL_RECORD_CAP
    require(retained - manager_ordinary_reserve(plan) >= ordinary_floor, "LATE_PLAN_MANAGER_ORDINARY_RECEIPT_RESERVE")
    # File write requests are charged before issue. The full retention
    # allocation includes the ordinary files and the dedicated UNKNOWN file.
    # The selected Manager SDK also writes the single-byte observer ACK.
    sdk_write_reserve = retained + 1
    owner = limits["R2"]["owners"].get("manager")
    require(type(owner) is dict and type(owner.get("write_bytes")) is int
            and owner["write_bytes"] >= sdk_write_reserve, "LATE_PLAN_MANAGER_RECEIPT_WRITE_RESERVE")

def manager_precreate_receipt_widths(plan, witness_endpoint):
    """Bound the four V1058 control files using the supplied plan and producer widths."""
    driver = plan["driver"]
    directory = plan["run_directory"]
    require(type(directory) is str and type(driver["bytes"]) is int and 0 < driver["bytes"] <= PLAN_CAP,
            "LATE_PLAN_MANAGER_BOOTSTRAP_SOURCE_SHAPE")
    contract = plan["issuer_formal_contract"].copy()
    require("r8_qpc_window" not in contract, "LATE_PLAN_MANAGER_CONTRACT_WINDOW_UNIQUE")
    # The final receipt inserts the independently observed process identifiers.
    # Reserve their maximal Win32 PID and FILETIME decimal widths.
    contract["commit_witness"] = {
        "authority_pid": 2**32 - 1,
        "authority_created": str(2**64 - 1),
        "endpoint": witness_endpoint,
    }
    compact = json.dumps(contract, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("ascii")
    contract_width = len(compact[:-1]) + len(b',"r8_qpc_window":') + 1024 + len(b'}\n')
    require(contract_width <= 8192, "LATE_PLAN_MANAGER_CONTRACT_READBACK_WIDTH")
    hex_id = "0" * 48
    digest = "0" * 64
    recipe_capacity = 4096
    metadata = {
        "expanded": {"bytes": 256 * 1024, "sha256": digest},
        "recipe_bytes": recipe_capacity,
        "recipe_sha256": digest,
        "driver": driver,
        "originals": [
            {"identity": hex_id, "bytes": PLAN_CAP, "directory": False},
            {"identity": hex_id, "bytes": driver["bytes"], "directory": False},
        ],
        "formal_native_starts": 0,
    }
    metadata_width = len((json.dumps(metadata, ensure_ascii=True, indent=2) + "\n").encode("ascii"))
    intent = {
        "schema": "g2-v577-private-observer-intent/1",
        "frame": {"path": str(Path(directory) / "bootstrap.frame.metadata.json"), "identity": hex_id,
                  "bytes": metadata_width, "sha256": digest},
        "maximum_starts": 1,
        "automatic_retries": 0,
        "formal_native_starts": 0,
    }
    return {
        "issuer_control_contract.json": contract_width,
        "bootstrap.frame.metadata.json": metadata_width,
        "observer.bootstrap.recipe.json": recipe_capacity,
        "management.create.intent.json": len((json.dumps(intent, ensure_ascii=True, indent=2) + "\n").encode("ascii")),
    }


def require_manager_precreate_receipt_reservation(plan, witness_endpoint):
    widths = manager_precreate_receipt_widths(plan, witness_endpoint)
    ordinary = local_retention(plan["manager_limits"]) - manager_ordinary_reserve(plan)
    required = sum(widths.values()) + MANAGER_RAW_STREAM_RESERVE + MANAGER_TERMINAL_RECORD_CAP
    require(ordinary >= required, "LATE_PLAN_MANAGER_PRECREATE_RECEIPT_RESERVE")


def require_issuer_tail_room(offsets, contract):
    """Reject impossible relative windows. The issuer must still verify its exact local QPC bounds."""
    require(type(offsets) is dict and type(contract) is dict, "ISSUER_TAIL_SHAPE")
    local = tuple(contract.get(k) for k in ("work_ms", "end_ms", "tail_reserved_ms"))
    require(all(type(v) is int for v in local), "ISSUER_TAIL_LOCAL_LIMITS")
    work, end, tail = local
    require(0 < work <= 120000 and work < end <= 180000 and 0 < tail <= end - work,
            "ISSUER_TAIL_LOCAL_LIMITS")
    shared = tuple(offsets.get(k) for k in ("entry_hard_ms", "issuer_work_ms", "issuer_hard_ms"))
    require(all(type(v) is int for v in shared), "ISSUER_TAIL_ROLE_ORDER")
    entry_end, issuer_work, issuer_end = shared
    require(0 < entry_end < issuer_work < issuer_end, "ISSUER_TAIL_ROLE_ORDER")
    latest = min(issuer_work, issuer_end - tail)
    require(entry_end < latest, "ISSUER_TAIL_REMOVES_ENTRY_WINDOW")
    return latest - entry_end


def terminal_window_bound(offsets, r8, manager_limits, observer):
    """Check signed relative envelopes in milliseconds. Durations are not grants."""
    require(type(offsets) is dict and type(r8) is dict and type(manager_limits) is dict
            and type(observer) is dict, "TERMINAL_CLOCK_SHAPE")
    local = manager_limits.get("R8")
    child = observer.get("observer_limits")
    require(type(local) is dict and type(child) is dict and type(child.get("R8")) is dict,
            "TERMINAL_CLOCK_OWNERS")
    for key in ("work_seconds", "tail_seconds"):
        require(type(local.get(key)) is int and local[key] > 0
                and type(child["R8"].get(key)) is int and child["R8"][key] == local[key],
                "TERMINAL_CLOCK_OWNERS")
    work = 1000 * local["work_seconds"]
    hard = work + 1000 * local["tail_seconds"]
    require(hard <= 120000 and work < hard, "TERMINAL_ENVELOPE")
    # The normal wait remains capped at 60 s unless a signed R8 row explicitly replaces it.
    wait_limit = r8.get("manager_observer_wait_ms", 60000)
    require(type(wait_limit) is int and 0 < wait_limit <= 90000, "TERMINAL_MANAGER_WAIT_LIMIT")
    margins = r8.get("terminal_reserve_ms")
    fields = {"approval_to_subject_epoch", "clock_bridge", "observer_report",
              "earliest_finalize", "last_approval_to_finalize"}
    require(type(margins) is dict and set(margins) == fields and
            all(type(x) is int and 0 <= x < hard for x in margins.values()) and
            all(margins[k] > 0 for k in fields if k != "earliest_finalize"), "TERMINAL_COST_INPUTS")
    keys = ("commit_until_ms", "approval_until_ms", "supervisor_work_ms", "supervisor_hard_ms",
            "root_work_ms", "root_hard_ms", "entry_work_ms", "entry_hard_ms", "issuer_work_ms",
            "issuer_hard_ms", "outer_hard_ms")
    require(all(type(offsets.get(k)) is int and offsets[k] > 0 for k in keys)
            and all(offsets[x] < offsets[y] for x,y in zip(keys,keys[1:]))
            and offsets["outer_hard_ms"] <= hard and offsets["issuer_work_ms"] <= work,
            "TERMINAL_ROLE_ORDER")
    approval = offsets["approval_until_ms"]
    subject = approval + margins["approval_to_subject_epoch"] + margins["clock_bridge"] + 30000
    require(subject < offsets["supervisor_work_ms"], "TERMINAL_SUBJECT_CLEANUP_WINDOW")
    timeout = observer.get("terminal_timeout_ms")
    issuer = offsets["issuer_hard_ms"]
    first = margins["earliest_finalize"]
    last = approval + margins["last_approval_to_finalize"]
    require(type(timeout) is int and 0 < timeout < hard and first <= approval
            and first + timeout > issuer and last + timeout < hard - 5000,
            "TERMINAL_OBSERVER_WAIT_RANGE")
    # Two serial stream joins, each up to five seconds after the issuer wait.
    visible = issuer + 10000 + margins["observer_report"]
    fence = min(work, hard - 5000, wait_limit)
    require(visible < fence and visible < offsets["outer_hard_ms"], "TERMINAL_OBSERVER_STREAM_COVERAGE")
    return {"wait_ms":wait_limit, "P_cleanup_edge_ms":subject, "issuer_wait_earliest_end_ms":first + timeout,
            "issuer_wait_latest_end_ms":last + timeout, "observer_data_edge_ms":visible,
            "manager_fence_ms":fence, "manager_slack_ms":fence - visible}


def bind_manager_plan(sdk, api, registration, approved_bytes, approved_sha256,
                      authority_original, observed_authority, endpoints, expected_console):
    """Return plan bytes to the protected publisher. Do not issue approval."""
    require(type(approved_bytes) is bytes and 0 < len(approved_bytes) <= PLAN_CAP
            and sha256(approved_bytes).hexdigest() == approved_sha256, "LATE_PLAN_APPROVED_BASE_BYTES")
    plan = json.loads(approved_bytes, object_pairs_hook=unique_members)
    require(type(plan) is dict and plan.get("scope") == "native-formal-positive-v693"
            and plan.get("dispatch_enabled") is True
            and type(plan.get("formal_native_starts")) is int and plan["formal_native_starts"] == 0
            and type(plan.get("formal_native_remaining")) is int and plan["formal_native_remaining"] == 1
            and type(plan.get("maximum_observer_starts")) is int and plan["maximum_observer_starts"] == 1,
            "LATE_PLAN_EXISTING_DISPATCH_SCOPE")
    resources = plan.get("formal_approved_resources")
    require(type(resources) is dict and set(resources) == RESOURCE_FIELDS
            and all(value is not None for value in resources.values()), "LATE_PLAN_EXISTING_RESOURCES")
    require(type(expected_console) is dict and set(expected_console) == {"pid", "created", "image"}
            and type(expected_console["pid"]) is int and 0 < expected_console["pid"] < 2**32
            and type(expected_console["created"]) is str and 0 < len(expected_console["created"]) <= 20
            and expected_console["created"].isascii() and expected_console["created"].isdecimal()
            and 0 < int(expected_console["created"]) < 2**64
            and str(int(expected_console["created"])) == expected_console["created"]
            and plan.get("admin_console") == expected_console, "LATE_PLAN_EXISTING_CONSOLE")
    formal = plan.get("native_positive")
    contract = plan.get("issuer_formal_contract")
    require(type(formal) is dict and set(formal) == CAPSULE_FIELDS
            and formal.get("schema") == "g2-native-positive-observer-capsule/2"
            and formal["authority_birth"] is None and formal["authority_endpoint"] is None
            and type(formal["observer_limits"]) is dict and type(formal["authority_limits"]) is dict
            and type(formal["terminal_timeout_ms"]) is int and formal["terminal_timeout_ms"] > 0,
            "LATE_PLAN_DYNAMIC_CAPSULE_SLOTS")
    require_observer_reservation(plan, formal)
    transport = require_manager_transport_reservation(plan['manager_limits'])
    require_native_joint_bh(resources["R7"], plan["manager_limits"], formal["observer_limits"])
    require_manager_receipt_reservation(plan)
    require_current_native_named_reservation(plan)
    require_native_receive_horizon(plan.get("r8_window_offsets_ms"), resources["R8"])
    terminal_window_bound(plan.get("r8_window_offsets_ms"), resources["R8"], plan["manager_limits"], formal)
    require_issuer_tail_room(plan.get("r8_window_offsets_ms"), contract)
    require(type(contract) is dict and contract.get("schema") == "g2-live-issuer-control-contract/1"
            and contract.get("state") == "APPROVED" and contract.get("formal_resources_approved") is True
            and type(contract.get("formal_P_creates_allowed")) is int and contract["formal_P_creates_allowed"] == 1
            and "commit_witness" in contract and contract["commit_witness"] is None,
            "LATE_PLAN_EXISTING_CONTRACT_SCOPE")
    require(type(endpoints) is dict and set(endpoints) == {"control", "observer", "witness"}
            and registration.valid_endpoint(endpoints["control"])
            and registration.valid_endpoint(endpoints["observer"])
            and registration.valid_witness_endpoint(endpoints["witness"])
            and len(set(endpoints.values())) == 3, "LATE_PLAN_ENDPOINT_SCOPE")
    require_manager_precreate_receipt_reservation(plan, endpoints["witness"])
    require(registration.live_shape(observed_authority) and not observed_authority["in_job"]
            and Path(observed_authority["image"]) == Path(sdk.INTERPRETER)
            and observed_authority["pid"] != expected_console["pid"]
            and observed_authority["created"] > int(expected_console["created"])
            and not authority_original.closed, "LATE_PLAN_AUTHORITY_BIRTH")
    authority = registration.verify_original(api, authority_original, observed_authority)
    token = api.token(authority_original)
    require(token["user_sid"] == sdk.OWNER_SID and token["type"] == 1
            and token["elevated"] == 1 and not token["appcontainer"], "LATE_PLAN_AUTHORITY_PRIMARY_TOKEN")

    formal["authority_birth"] = authority.copy()
    formal["authority_endpoint"] = endpoints["observer"]
    contract["commit_witness"] = {"authority_pid": authority["pid"],
                                  "authority_created": str(authority["created"]),
                                  "endpoint": endpoints["witness"]}
    result = sdk.bounded_canonical(plan, PLAN_CAP)
    require(transport["work_calls"] >= MANAGER_BOOTSTRAP_CALLS
            and transport["work_read_bytes"] >= MANAGER_BOOTSTRAP_FIXED_READ_REQUESTS + len(result),
            "LATE_PLAN_MANAGER_BOOTSTRAP_RESERVATION")
    return result
