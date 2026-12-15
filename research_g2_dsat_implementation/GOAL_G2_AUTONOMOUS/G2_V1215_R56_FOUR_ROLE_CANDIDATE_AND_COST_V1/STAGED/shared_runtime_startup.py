"""Bind authorized R56 catalogue rows to a two-handle serial source window."""

import os


BINDING_FIELDS = {"attempt", "role", "offer_bytes", "approved_offer_sha256", "observe_originals",
                  "reserve_serial_window", "acquire_source", "release_source", "receive_final_release"}


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def install(role, binding, backend, catalogue_module, image_module):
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
        verify_live_images=verify_images,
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
