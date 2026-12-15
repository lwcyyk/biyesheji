"""Compare the observer's local R2/R6 owner row to its reserved joint row."""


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
