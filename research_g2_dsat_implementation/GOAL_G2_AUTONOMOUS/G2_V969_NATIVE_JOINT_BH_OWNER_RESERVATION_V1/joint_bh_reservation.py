"""Check joint B-H retention before the first writer can use a local cap."""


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
