"""Build the compact positive bootstrap from independently admitted sources."""

from hashlib import sha256
import json


def require(value, issue):
    if not value:
        raise ValueError(issue)


def positive_hex(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


def positive_capsule(plan, dynamic):
    names = ("directory", "private_sddl", "contract_ref", "ack_read_handle", "shared_deadline")
    policy = ("schema", "observer_limits", "authority_birth", "authority_limits", "terminal_timeout_ms")
    handoff = ("authority_pipe_handle", "authority_process_handle", "control_directory_reference")
    require(type(dynamic) is dict and set(dynamic) == set(names) | {"positive_handoff"},
            "POSITIVE_RECIPE_DYNAMIC_SHAPE")
    formal = plan.get("native_positive")
    require(type(formal) is dict and set(formal) == set(policy)
            and formal["schema"] == "g2-native-positive-observer-capsule/1",
            "POSITIVE_RECIPE_PINNED_POLICY_REQUIRED")
    live = dynamic["positive_handoff"]
    require(type(live) is dict and set(live) == set(handoff), "POSITIVE_RECIPE_HANDOFF_SHAPE")
    handles = (dynamic["ack_read_handle"], live["authority_pipe_handle"], live["authority_process_handle"])
    require(all(type(handle) is int and 0 < handle < 2**64 for handle in handles)
            and len(set(handles)) == 3, "POSITIVE_RECIPE_HANDOFF_HANDLES")
    directory_reference = live["control_directory_reference"]
    require(type(directory_reference) is dict and directory_reference.get("path") == dynamic["directory"]
            and positive_hex(directory_reference.get("identity"), 48)
            and positive_hex(directory_reference.get("descriptor_sha256"), 64)
            and type(directory_reference.get("ordinary_maximum")) is int
            and 0 <= directory_reference["ordinary_maximum"] <= 0xffffffff
            and not directory_reference["ordinary_maximum"] & 0xD0156,
            "POSITIVE_RECIPE_CONTROL_DIRECTORY")
    native_positive = {key: formal[key] for key in policy}
    native_positive.update({key: live[key] for key in handoff})
    return {
        "directory": dynamic["directory"], "private_sddl": dynamic["private_sddl"],
        "source_records": plan["observer_source_records"], "runtime_sources": plan["runtime_sources"],
        "contract_ref": dynamic["contract_ref"], "ack_read_handle": dynamic["ack_read_handle"],
        "shared_deadline": dynamic["shared_deadline"], "native_positive": native_positive,
    }


def positive_recipe(plan, dynamic, driver, catalogue_ref, driver_ref):
    """The parent has already read both protected source bodies on the same handles."""
    require(plan["driver"]["bytes"] == len(driver) == driver_ref["bytes"]
            and plan["driver"]["sha256"] == driver_ref["sha256"]
            and sha256(driver).hexdigest() == driver_ref["sha256"], "POSITIVE_RECIPE_DRIVER_BYTES")
    require(positive_hex(catalogue_ref.get("identity"), 48) and positive_hex(driver_ref.get("identity"), 48)
            and catalogue_ref["identity"] != driver_ref["identity"], "POSITIVE_RECIPE_SOURCE_IDENTITIES")
    capsule = positive_capsule(plan, dynamic)
    header = ("CAPSULE = " + repr(capsule) + "\n").encode("utf-8")
    require(len(header) + len(driver) <= 256 * 1024, "POSITIVE_RECIPE_EXPANDED_CAP")
    digest = sha256(header)
    digest.update(driver)
    recipe = {"schema": "g2-v650-observer-positive-bootstrap-recipe/1",
              "plan": catalogue_ref, "driver": driver_ref, "dynamic": dynamic,
              "expanded": {"bytes": len(header) + len(driver), "sha256": digest.hexdigest()}}
    wire = (json.dumps(recipe, ensure_ascii=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    require(len(wire) <= 4096, "POSITIVE_RECIPE_WIRE_CAP")
    return wire, recipe


def positive_launch_handles(launch_copies, boot_originals, authority_copies, dynamic):
    """Return stdio/ACK, protected source originals, then authority launch copies."""
    require(len(launch_copies) == 4 and len(boot_originals) == len(authority_copies) == 2,
            "POSITIVE_LAUNCH_VECTOR_WIDTH")
    handles = [*launch_copies, *boot_originals, *authority_copies]
    values = [handle.value for handle in handles]
    require(all(not h.closed for h in handles) and all(type(value) is int and value > 0 for value in values)
            and len(set(values)) == len(values), "POSITIVE_LAUNCH_VECTOR_DISTINCT_OR_LIVE")
    live = dynamic["positive_handoff"]
    require(values[3] == dynamic["ack_read_handle"]
            and values[-2:] == [live["authority_pipe_handle"], live["authority_process_handle"]],
            "POSITIVE_LAUNCH_VECTOR_HANDOFF_JOIN")
    return handles
