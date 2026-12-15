"""Price a current V619 prefix catalogue without constructing an approval."""

import _winapi
import base64
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SAMPLE = HERE / "role_prefixes.actual.json"
BODY_CHUNK = 65536
LIMIT = 33554432
KERNEL = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
query = KERNEL.GetFileInformationByHandleEx
query.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)
query.restype = wintypes.BOOL


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def normal(path):
    return os.path.normcase(os.path.normpath(path))


def ref(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def identity(handle):
    raw = ctypes.create_string_buffer(24)
    if not query(handle, 18, raw, len(raw)):
        raise ctypes.WinError(ctypes.get_last_error(), "source file identifier")
    data = raw.raw
    return f"{int.from_bytes(data[:8], 'little'):016x}" + data[8:].hex()


def disk_object(path):
    flag_open_reparse_point = 0x00200000
    handle = _winapi.CreateFile(path, 0x80000080, 1, 0, 3, flag_open_reparse_point, 0)
    try:
        descriptor = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        _winapi.CloseHandle(handle)
        raise
    try:
        before = os.fstat(descriptor)
        file_id = identity(handle)
        requested = 0
        remaining = before.st_size
        digest = sha256()
        while remaining:
            width = min(BODY_CHUNK, remaining)
            body = os.read(descriptor, width)
            require(len(body) == width, "PREFIX_DISK_SHORT_READ")
            remaining -= width
            requested += width
            digest.update(body)
        require(os.read(descriptor, 1) == b"", "PREFIX_DISK_EOF")
        after = os.fstat(descriptor)
        require((before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns)
                and identity(handle) == file_id, "PREFIX_DISK_IDENTITY_CHANGED")
        return {"path": path, "identity": file_id, "bytes": before.st_size, "sha256": digest.hexdigest(),
                "body_read_requested": requested + 1, "EOF": True}
    finally:
        os.close(descriptor)


def read_basis(path):
    return json.loads(path.read_bytes())


def create(path, value):
    body = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        require(stream.write(body) == len(body), "PREFIX_CATALOGUE_WRITE")


if __name__ == "__main__":
    out = HERE / "census_read_floor.actual.json"
    require(not out.exists(), "PREFIX_CATALOGUE_ALREADY_RECORDED")
    sample = read_basis(SAMPLE)
    require(sample["state"] == "PASS_CURRENT_V619_PREFIX_CENSUS_ONLY" and sample["formal_R56_starts"] == 0,
            "PREFIX_CENSUS_NOT_PASS")
    capacity_path = ROOT / "G2_V668_R56_V619_PHYSICAL_SCOPE_AND_CERTIFICATE_CAPACITY_V1.json"
    prior_path = ROOT / "G2_V700_R56_ROLE_CATALOGUE_AND_JOINT_READ_FLOOR_V1.json"
    w_path = ROOT / "G2_V613_R56_SAME_W_CONSUMED_SOURCE_COMPONENT_V1" / "same_W.actual.json"
    capacity, prior, work = [read_basis(p) for p in (capacity_path, prior_path, w_path)]
    require(prior["formal_catalogues_instantiated"] is False, "PREFIX_NO_PRIOR_APPROVED_CERTIFICATES")
    old_by_path = {normal(row["path"]): row for row in capacity["full_scope_reference"]}
    literal = {}
    role_sets = {}
    for row in sample["rows"]:
        require(row["original_close_returned"] and row["stdout_EOF"] and row["stderr_EOF"] and row["exit_code"] == 0,
                "PREFIX_TERMINAL_EVIDENCE")
        require(row["birth"]["pid"] == row["terminal"]["pid"] and row["birth"]["created"] == row["terminal"]["created"],
                "PREFIX_TERMINAL_INSTANCE")
        require(json.loads(base64.b64decode(row["stdout_base64"], validate=True)) == row["prefix"], "PREFIX_RAW_PARSE")
        require(not base64.b64decode(row["stderr_base64"], validate=True), "PREFIX_STDERR")
        origins = row["prefix"]["origins"]
        py = {normal(x["path"]): x["path"] for x in origins}
        caches = {normal(x["existing_cache"]): x["existing_cache"] for x in origins if x["existing_cache"]}
        images = {normal(path): path for path in row["images"]}
        literal.update(py)
        literal.update(caches)
        literal.update(images)
        role_sets[row["role"]] = {"py": set(py), "cache": set(caches), "image": set(images),
                                   "self": normal(row["prefix"]["role_path"])}
    require(set(role_sets) == {"ROOT", "H", "L", "W"}, "PREFIX_ROLE_SET")

    # First workload sources already established by the same-W comparison.
    observed_t01 = {**work["same_W_t01"]["compiled_python"]["rows"], **work["same_W_t01"]["mapped_extensions"]}
    require(len(observed_t01) == 6, "PREFIX_T01_SOURCE_SET")
    for row in observed_t01.values():
        literal[normal(row["path"])] = row["path"]
    files = {key: disk_object(path) for key, path in sorted(literal.items())}
    new_paths = set(files) - old_by_path.keys()
    drifted = {key for key in files.keys() & old_by_path.keys()
               if any(files[key][field] != old_by_path[key][field] for field in ("identity", "bytes", "sha256"))}
    for row in observed_t01.values():
        current = files[normal(row["path"])]
        require(current["identity"] == row["identity"], "PREFIX_T01_PHYSICAL_CHANGED")
        if "sha256" in row:
            require(current["sha256"] == row["sha256"] and current["bytes"] == row["bytes"], "PREFIX_T01_BYTES_CHANGED")

    def body(keys):
        return sum(files[key]["bytes"] for key in keys)

    t01 = {normal(row["path"]) for row in observed_t01.values()}
    candidate = {}
    for name, source in role_sets.items():
        keys = source["py"] | source["cache"] | source["image"]
        if name != "ROOT":
            keys = keys - {source["self"]}
        candidate[name] = keys | (t01 if name in ("ROOT", "L", "W") else set())
    inner = candidate["L"] | candidate["W"]
    stable_images = set.intersection(*(source["image"] for source in role_sets.values()))
    pair = {key for key in stable_images if Path(key).name in ("python312.dll", "kernelbase.dll")}
    require(len(pair) == 2 and 3 * body(pair) > LIMIT, "PREFIX_MINIMAL_TWO_IMAGE_COUNTEREXAMPLE")

    floor = prior["joint_32MiB_reference"]["fixed_prefix_and_named_inputs_floor"]
    routes = {
        "ROOT": candidate["ROOT"], "H": candidate["H"], "inner_L_W": inner,
    }
    root_body, host_body, inner_body = (body(routes[name]) for name in ("ROOT", "H", "inner_L_W"))
    joint_body = root_body + host_body + 2 * inner_body
    record = {
        "state": "V619_CURRENT_PREFIX_ROWS_INSTANTIATED_FOR_CONDITIONAL_READ_FLOOR",
        "basis": {"prefixes": ref(SAMPLE), "V668": ref(capacity_path), "V700": ref(prior_path), "V613": ref(w_path)},
        "scopes": {
            "loaded_prefixes": "Current physical protected Python and exact V619 prepare plus runtime initialization. Four ordinary fixture processes independently observed live mappings and closed original exit-0 processes with both EOFs.",
            "disk_object_binding": "Fresh same-handle file ID, bytes, SHA-256 and EOF for the named paths after the prefix samples. This does not join a live mapped image to its backing handle.",
            "R2_test": "Conditional on preserving the observed prefix origins and mapped image paths in the corresponding full-body certificates. A 32 MiB historical comparison is used. Formal resources remain unset.",
        },
        "sources": files,
        "path_comparison": {"not_in_V668": sorted(new_paths), "same_path_differing_identity_length_or_digest": sorted(drifted)},
        "source_census": {role: {"observed_image_count": len(value["image"]), "observed_image_body": body(value["image"]),
                                 "observed_module_path_count": len(value["py"]), "observed_existing_cache_count": len(value["cache"]),
                                 "loaded_prefix_requested_bytes": next(row["prefix"]["named_loader_charge"]["read_bytes"]
                                                                        for row in sample["rows"] if row["role"] == role)}
                          for role, value in role_sets.items()},
        "catalogues_under_observed_prefix_assumption": {name: {"objects": len(keys), "bodies": body(keys), "keys": sorted(keys)}
                                                        for name, keys in routes.items()},
        "same_W_T01_rows_carried": sorted(t01),
        "two_named_images_only": {"paths": [files[key] for key in sorted(pair)], "one_copy_bodies": body(pair),
                                  "H_L_W_three_reads_body_floor": 3 * body(pair), "excess_over_32MiB": 3 * body(pair) - LIMIT,
                                  "joint_assumption": "Even with zero ROOT body cost and all other named reads omitted, the frozen H/L/W loops each read both of these image bodies if listed."},
        "joint_read_comparison": {"historical_reference_bytes": LIMIT, "ROOT_H_plus_two_inner_body_bytes": joint_body,
                                  "known_other_prefix_bytes_from_V700": floor, "conditional_named_floor_bytes": joint_body + floor,
                                  "conditional_gap_bytes": joint_body + floor - LIMIT,
                                  "excluded": "Formal source changes after prefix, same-live backing checks, bootstrap implicit reads, capture, first-failure tail, and all remaining resource counters."},
        "preparation_disk_read_requested_bytes": sum(value["body_read_requested"] for value in files.values()),
        "formal_catalogues_approved": False, "formal_R56": "NOT_RUN", "formal_R56_limit_R2": None,
        "actual_formal_R56_overrun": "UNKNOWN", "formal_native_starts": 0, "formal_native_remaining": 1,
        "protected_writes": 0, "goal_complete": False,
    }
    create(out, record)
    print(json.dumps({"state": record["state"], "two_image_gap": record["two_named_images_only"]["excess_over_32MiB"],
                      "conditional_named_floor": record["joint_read_comparison"]["conditional_named_floor_bytes"],
                      "new_paths": len(new_paths), "drifted_paths": len(drifted)}, ensure_ascii=False))
