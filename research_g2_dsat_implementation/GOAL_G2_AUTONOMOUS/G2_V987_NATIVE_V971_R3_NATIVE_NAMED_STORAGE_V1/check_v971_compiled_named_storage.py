"""Read compiled V971 R3 constants from COFF without linking or executing a role."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V971 = ROOT / "G2_V971_NATIVE_ISSUER_TRACE_AUTHORIZATION_SAME_BUILD_V1"
TAG = 0x473252330001


def reference(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def pinned(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest, path
    return raw


def save(path, raw):
    with path.open("xb") as file:
        file.write(raw)
        file.flush()
        os.fsync(file.fileno())


def read_layout(obj):
    machine, section_count, _, _, _, optional_size, _ = struct.unpack_from("<HHIIIHH", obj)
    assert machine == 0x8664 and optional_size == 0 and section_count < 4096
    matches = []
    for i in range(section_count):
        at = 20 + 40 * i
        name = obj[at:at + 8].rstrip(b"\x00")
        if name == b".g2r3":
            width, pointer = struct.unpack_from("<II", obj, at + 16)
            assert width == 32 and 20 <= pointer <= len(obj) - width
            matches.append(struct.unpack_from("<QQQQ", obj, pointer))
    (tag, named, stack, required), = matches
    assert tag == TAG and named > 0 and stack == 1048576 and required == named + stack
    return {"role_named_data_expression_bytes": named, "stack_reservation_bytes": stack,
            "selected_named_and_stack_reservation_bytes": required}


def expressions(role, source):
    if role == "Entry":
        assert b"named < ENTRY_NAMED_BYTES" in source
        return "ENTRY_NAMED_BYTES - 1048576ULL", "ENTRY_NAMED_BYTES"
    if role == "ROOT":
        assert b"n<ROOT_NATIVE_STORAGE_BYTES+1048576" in source
        return "ROOT_NATIVE_STORAGE_BYTES", "ROOT_NATIVE_STORAGE_BYTES + 1048576ULL"
    if role == "S":
        assert b"n<NATIVE_STORAGE_BYTES+1048576" in source
        return "NATIVE_STORAGE_BYTES", "NATIVE_STORAGE_BYTES + 1048576ULL"
    assert role == "issuer"
    prefix = b"(size_t)NATIVE_STORAGE_BYTES+sizeof(prep)+sizeof(entry_preparation)+"
    assert source.count(prefix) == 1
    begin = source.index(prefix)
    end = source.index(b"));", begin) + 1
    expression = source[begin:end].decode("ascii")
    assert expression.endswith("sizeof(commit_witness)")
    return expression, f"({expression}) + 1048576ULL"


def probe(role, row):
    folder = HERE / role
    folder.mkdir()
    src = Path(row["source"]["path"])
    source = pinned(src, row["source"]["sha256"])
    assert row["source"] == reference(src, source)
    assert row["PE"]["stack_reserve"] == 1048576
    named, required = expressions(role, source)
    relative_src = src.as_posix()
    wrapper = f'''#include "{relative_src}"
#pragma section(".g2r3", read)
__declspec(allocate(".g2r3")) const unsigned __int64 g2_r3_values[] = {{
    0x{TAG:x}ULL, (unsigned __int64)({named}), 1048576ULL, (unsigned __int64)({required})
}};
'''.encode("utf-8")
    c_path, obj_path = folder / "read_layout.c", folder / "read_layout.obj"
    save(c_path, wrapper)
    existing = row["args"]
    cut = existing.index("/link")
    args = [arg for arg in existing[:cut] if arg != str(src) and not arg.startswith("/Fo")]
    assert "/W4" in args and "/WX" in args and "/utf-8" in args
    assert Path(args[0]).name.lower() == "cl.exe"
    args += ["/c", "/Fo" + str(obj_path), str(c_path)]
    done = subprocess.run(args, cwd=folder, capture_output=True, timeout=45, check=False)
    save(folder / "compiler.stdout.raw", done.stdout)
    save(folder / "compiler.stderr.raw", done.stderr)
    assert done.returncode == 0, (role, done.returncode)
    obj = obj_path.read_bytes()
    result = read_layout(obj)
    return {**result, "original_source": row["source"], "wrapper": reference(c_path, wrapper),
            "compiled_object": reference(obj_path, obj), "original_PE": row["PE"], "compiler": args[0],
            "build_exit": done.returncode}


build_path = V971 / "native_same_build.actual.json"
raw = pinned(build_path, "7ca25514671386036260b0488ce88621524c01ed90e050c42502efd979bfde14")
build = json.loads(raw)
assert build["state"] == "PASS_FOUR_BOUND_NATIVE_BUILDS" and build["native_role_starts"] == 0
with ThreadPoolExecutor(max_workers=2) as pool:
    pending = {role: pool.submit(probe, role, build["builds"][role]) for role in ("S", "ROOT", "Entry", "issuer")}
    roles = {role: job.result() for role, job in pending.items()}
assert len({value["role_named_data_expression_bytes"] for value in roles.values()}) > 1
declared = sum(value["role_named_data_expression_bytes"] for value in roles.values())
stacks = sum(value["stack_reservation_bytes"] for value in roles.values())
selected = sum(value["selected_named_and_stack_reservation_bytes"] for value in roles.values())

result = {
    "schema": "g2-v987-native-v971-four-role-compiled-named-storage/1",
    "state": "CURRENT_NATIVE_ROLE_NAMED_FLOORS_COMPILED_WITHOUT_ROLE_STARTS",
    "build": reference(build_path, raw), "roles": roles,
    "conditional_all_four_native_owners_same_window": {
        "source_named_data_bytes": declared, "declared_stack_reservations_bytes": stacks,
        "minimum_selected_reservation_bytes": selected,
        "actual_joint_window_known": False,
    },
    "scope": "V971 compiled named-storage expressions and reserved stack sizes. Issuer expression is from the layout-only reporting branch.",
    "not_established": ["actual same-attempt four-role co-residency", "shared and transfer handle peaks",
        "Python manager, observer and authority named buffers", "physical working set and commit"],
    "formal_R3_approved": None, "formal_native_starts": 0, "formal_native_remaining": 1,
    "native_role_starts": 0, "linked_diagnostic_programs": 0, "protected_writes": 0,
}
save(HERE / "compiled_named_storage.actual.json", (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print(json.dumps({"state": result["state"], "role_floors": {
    role: facts["selected_named_and_stack_reservation_bytes"] for role, facts in roles.items()}, "same_window_floor": selected}))
