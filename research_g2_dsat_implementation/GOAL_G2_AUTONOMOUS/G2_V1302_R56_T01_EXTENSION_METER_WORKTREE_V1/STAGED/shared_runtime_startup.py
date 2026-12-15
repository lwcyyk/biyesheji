"""Bind authorized R56 catalogue rows to a two-handle serial source window."""

import os
import _winapi
from _sha2 import sha256


BINDING_FIELDS = {"attempt", "role", "offer_bytes", "approved_offer_sha256", "observe_originals",
                  "reserve_serial_window", "acquire_source", "release_source", "receive_final_release"}


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def verify_terminal(backend, image_module, rows, native, ledger, counter):
    """Compare this process to the fixed entry set plus the required worker extensions."""
    budget = native.budget
    count = len(rows)
    need(0 < count <= 64 and not native.ownership_unknown and not native.direct_views
         and not native.pending_api and not native.native_return_slots, "R56_TERMINAL_CUSTODY")
    calls, read = 3 + 13 * count, 6148 + 2200 * count
    lock = native.direct_lock if ledger is None else ledger._lock
    with lock:
        if ledger is not None:
            need(ledger.native is native and ledger.budget is budget and counter is None,
                 "R56_TERMINAL_OWNER")
            ledger.admit_native(2)
            counter = ledger.counter
        else:
            need(len(native.handles) + 2 <= budget.limits["handles"], "R56_TERMINAL_HANDLES")
        need(type(counter) is dict and counter["calls"] + calls <= 10000
             and counter["read_bytes"] + read <= 33554432, "R56_TERMINAL_IO_RESERVE")
        need(budget.used["win32"] + calls + native.cleanup_reserve <= budget.limits["win32"]
             and budget.used["io"] + calls <= budget.limits["io"], "R56_TERMINAL_NATIVE_RESERVE")
        if "read_bytes" in budget.used:
            need(budget.used["read_bytes"] + read <= budget.limits["read_bytes"], "R56_TERMINAL_BYTE_RESERVE")
        budget.io_admit("terminal.mapping")
        if ledger is not None:
            ledger.charge("terminal_mapping_reservation", calls=calls, read=read)
        else:
            counter["calls"] += calls
            counter["read_bytes"] += read
            budget.take("io", calls)
            budget.take("win32", calls)
            if "read_bytes" in budget.used:
                budget.take("read_bytes", read)
        pending = {}
        returned = []
        def acquire(ordinal, row):
            need(not pending and ordinal == len(returned) + 1, "R56_TERMINAL_ACQUIRE_ORDER")
            budget.io_admit("terminal.mapping")
            pending["ordinal"] = ordinal
            try:
                handle = _winapi.CreateFile(row["path"], 0x80000000, 1, 0, 3, 0x00200000, 0)
            except OSError:
                pending.clear()
                raise
            pending["handle"] = handle
            return handle
        def released(ordinal, row):
            need(pending.get("ordinal") == ordinal and "handle" in pending, "R56_TERMINAL_RELEASE")
            returned.append(row["identity"])
            pending.clear()
        try:
            actual = image_module.verify_serial_images(backend, os.path, [dict(r) for r in rows],
                                                      acquire, released)
        finally:
            if pending:
                native.ownership_unknown = True
                native.terminal_mapping_unconfirmed = pending.copy()
        budget.io_admit("terminal.mapping")
        expected = {os.path.normcase(os.path.normpath(r["path"])): r["identity"] for r in rows}
        need(len(expected) == len(set(expected.values())) == count and len(returned) == count
             and actual["all_leases_closed"] is True and actual["acquired_leases"] == count
             and actual["local_mapped_source_handle_peak"] == 2
             and actual["explicit_full_body_read_requests"] == 0
             and len(actual["matched"]) == count, "R56_TERMINAL_COMPLETE")
        for ix, (key, item) in enumerate(zip(sorted(expected), actual["matched"], strict=True)):
            need(os.path.normcase(os.path.normpath(item["path"])) == key
                 and item["identity"] == expected[key] == returned[ix] and item["lease_closed"] is True
                 and type(item["status"]) is int and item["status"] == 0, "R56_TERMINAL_WRONG_ROW")
        actual_calls = actual["named_native_calls"] + count
        actual_read = actual["named_native_metadata_requests"]
        need(actual_calls <= calls and actual_read <= read, "R56_TERMINAL_UNDERESTIMATE")
        return dict(state="TERMINAL_IMAGES_CONFIRMED", matched=count, calls_reserved=calls,
                    calls_observed=actual_calls, read_reserved=read, read_observed=actual_read,
                    release_returns=len(returned), peak_local_handles=2,
                    ordered_identity_sha256=sha256("".join(returned).encode("ascii")).hexdigest())


def install(role, binding, backend, catalogue_module, image_module, *, extensions):
    """An authenticated issuer supplies these callbacks from the qualified startup route."""
    need(type(binding) is dict and set(binding) == BINDING_FIELDS and binding["role"] == role
         and all(callable(binding[key]) for key in ("observe_originals", "reserve_serial_window",
                                                    "acquire_source", "release_source", "receive_final_release")),
         "R56_SERIAL_STARTUP_SCOPE")
    reserve = binding["reserve_serial_window"]
    acquire = binding["acquire_source"]
    release = binding["release_source"]
    receive_final_release = binding["receive_final_release"]

    def verify_images():
        need(reserve(reservation.copy()) is True, "R56_SERIAL_STARTUP_BUDGET")
        actual = image_module.verify_serial_images(backend, os.path, selected, acquire, release)
        need(type(actual) is dict and actual.get("all_leases_closed") is True
             and actual.get("local_mapped_source_handle_peak") == 2 and actual.get("acquired_leases") == len(selected)
             and type(actual.get("matched")) is list and len(actual["matched"]) == len(selected)
             and all(type(item) is dict and set(item) == {"path", "identity", "status", "lease_closed"}
                     and item["lease_closed"] is True for item in actual["matched"]), "R56_SERIAL_STARTUP_RELEASE_PROOF")
        terminal = receive_final_release(12)
        need(type(terminal) is bytes and terminal == len(selected).to_bytes(4, "little") + b"CLOSE-OK",
             "R56_SERIAL_STARTUP_FINAL_RELEASE")
        actual["matched"] = [{k: row[k] for k in ("path", "identity", "status")} for row in actual["matched"]]
        return actual

    binding_result = catalogue_module.SharedRuntimeCatalogue(
        role=role, expected_attempt=binding["attempt"], offer_bytes=binding["offer_bytes"],
        approved_offer_sha256=binding["approved_offer_sha256"], observe_originals=binding["observe_originals"],
        verify_live_images=verify_images, required_extensions=extensions,
        verify_terminal_images=lambda rows, owner, ledger, counter: verify_terminal(
            backend, image_module, rows, owner, ledger, counter),
    )
    selected = [{"path": path, "bytes": size, "sha256": digest, "identity": identity}
                for path, (size, digest, identity) in sorted(binding_result.shareable.items())]
    count = len(selected)
    reservation = {
        # One additional unexpected image name can be read before refusal.
        "native_calls": 3 + 12 * count,
        "native_metadata_read_bytes": 6148 + 2200 * count,
        "simultaneous_source_handles": 2,
        "source_transfers": count,
        "issuer_final_release_wire_bytes": 12,
    }
    return binding_result
