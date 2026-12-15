"""Join an already qualified startup binding to one R56 role's catalogue reader."""

import os


BINDING_FIELDS = {"attempt", "role", "offer_bytes", "approved_offer_sha256", "source_handles",
                  "observe_originals", "reserve_mapping"}


def need(condition, label):
    if not condition:
        raise ValueError(label)


def install(role, binding, backend, catalogue_module, image_module):
    """The external startup owner authenticates the two channels and both originals.

    observe_originals accounts for its real queries while checking the originals.
    reserve_mapping precharges the checked role budget before local native I/O.
    """
    need(type(binding) is dict and set(binding) == BINDING_FIELDS and binding["role"] == role
         and callable(binding["observe_originals"]) and callable(binding["reserve_mapping"]),
         "R56_SHARED_STARTUP_SCOPE")
    rows = binding["source_handles"]
    need(type(rows) is list and 0 < len(rows) <= 64
         and all(type(row) is dict and set(row) == {"path", "identity", "bytes", "sha256", "handle"}
                 and type(row["handle"]) is int and 0 < row["handle"] < 2**64 for row in rows)
         and len({row["handle"] for row in rows}) == len(rows), "R56_SHARED_STARTUP_HANDLES")
    offered_handles = [row.copy() for row in rows]
    reserve_mapping = binding["reserve_mapping"]
    mapped_objects = len(offered_handles)
    # One terminal unexpected image can be named before the proof refuses it.
    calls = 3 + 10 * mapped_objects
    metadata = 6148 + 2144 * mapped_objects

    def verify_images():
        need(reserve_mapping(calls, metadata) is True, "R56_SHARED_STARTUP_MAPPING_BUDGET")
        return image_module.observe_shared_images(backend, os.path, offered_handles)

    result = catalogue_module.SharedRuntimeCatalogue(
        role=role, expected_attempt=binding["attempt"], offer_bytes=binding["offer_bytes"],
        approved_offer_sha256=binding["approved_offer_sha256"], observe_originals=binding["observe_originals"],
        verify_live_images=verify_images,
    )
    initial = {}
    for row in offered_handles:
        path, size, digest = catalogue_module.reference(row)
        need(path not in initial, "R56_SHARED_STARTUP_HANDLE_PATH_ALIAS")
        initial[path] = (size, digest, row["identity"])
    need(initial == result.shareable, "R56_SHARED_STARTUP_HANDLE_CATALOGUE")
    return result
