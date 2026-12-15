"""Check a named-data ceiling over supplied concurrent owner windows."""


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
