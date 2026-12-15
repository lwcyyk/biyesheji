"""Inspect one ordinary R47 preflight process while its runtime roster is held."""

import sys

CODE_OPENS = []
DLL_REQUESTS = []
AUDIT_OVERFLOW = False
AUDIT_ENABLED = len(sys.argv) >= 2 and sys.argv[1] == "--child"


def observe_open(event, args):
    global AUDIT_OVERFLOW
    if not AUDIT_ENABLED or not args or type(args[0]) is not str:
        return
    path = args[0]
    if event == "ctypes.dlopen":
        target = DLL_REQUESTS
    elif event == "open" and path.casefold().endswith((".py", ".pyc", ".pyd", ".dll", ".exe")):
        target = CODE_OPENS
    else:
        return
    if len(path) > 1023 or len(target) >= 256:
        AUDIT_OVERFLOW = True
    else:
        target.append(path)


if AUDIT_ENABLED:
    sys.addaudithook(observe_open)

import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRIOR = ROOT / "G2_V853_R47_OUTER_RUNTIME_SOURCE_CUSTODY_V1" / "check_runtime_custody.py"
PRIOR_SHA = "0196e5cd7b98b3b0c25cc7c0ff4b03c338f2d2a3f0332289c7c95a64c791c079"
MAPPER = HERE / "mapped_image_bindings.py"
MAPPER_SHA = "6245f11c7440283908eb7f9a609cff4979952e57b82c6f3d066e95ed5a0e4a70"


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def load_defs(path, size, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and sha256(raw).hexdigest() == digest, "V854_SOURCE_PIN")
    ns = {"__name__": "_v854_definitions", "__file__": str(path)}
    exec(compile(raw, str(path), "exec"), ns)
    return ns


def path_key(path):
    return os.path.normcase(os.path.normpath(path))


def loaded_images(mapper):
    kernel = mapper["boot_kernel_library"]()
    handle, dword = ctypes.c_void_p, ctypes.c_uint32
    current = kernel.GetCurrentProcess
    current.argtypes, current.restype = [], handle
    enumerate_modules = kernel.K32EnumProcessModulesEx
    enumerate_modules.argtypes = [handle, ctypes.POINTER(handle), dword, ctypes.POINTER(dword), dword]
    enumerate_modules.restype = ctypes.c_int
    get_name = kernel.K32GetModuleFileNameExW
    get_name.argtypes = [handle, handle, ctypes.POINTER(ctypes.c_wchar), dword]
    get_name.restype = dword
    process = current()
    modules, actual = (handle * 256)(), dword()
    need(enumerate_modules(process, modules, ctypes.sizeof(modules), ctypes.byref(actual), 3)
         and 0 < actual.value <= ctypes.sizeof(modules) and actual.value % ctypes.sizeof(handle) == 0,
         "V854_MAPPED_IMAGE_ENUMERATION")
    count = actual.value // ctypes.sizeof(handle)
    paths = []
    for module in modules[:count]:
        name = ctypes.create_unicode_buffer(1024)
        width = get_name(process, module, name, len(name))
        need(0 < width < len(name) and os.path.isabs(name.value), "V854_MAPPED_IMAGE_PATH")
        paths.append(name.value)
    times = (ctypes.c_uint64 * 4)()
    get_times = kernel.GetProcessTimes
    get_times.argtypes = [handle] + [ctypes.c_void_p] * 4
    get_times.restype = ctypes.c_int
    need(get_times(process, *(ctypes.byref(times, 8 * index) for index in range(4))), "V854_BIRTH")
    return modules[:count], paths, str(times[0]), count + 3


def current_python_sources(catalogue):
    held = {path_key(entry["path"]) for entry in catalogue}
    paths = set()
    for module in tuple(sys.modules.values()):
        spec = getattr(module, "__spec__", None)
        origin = getattr(spec, "origin", None)
        if type(origin) is str and os.path.isabs(origin):
            paths.add(path_key(origin))
    return {"count": len(paths), "in_roster": sorted(paths & held), "outside_roster": sorted(paths - held)}


def record(path, value, width):
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    need(len(raw) <= width, "V854_RECEIPT_CAP")
    with path.open("xb", buffering=0) as result:
        need(result.write(raw) == len(raw), "V854_RECEIPT_SHORT_WRITE")
        os.fsync(result.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def child(guard):
    global AUDIT_ENABLED
    exit_code = guard["main"](sys.argv[2])
    need(exit_code == 1, "V854_EXPECTED_PREFLIGHT_REFUSAL")
    AUDIT_ENABLED = False
    mapper = load_defs(MAPPER, 4613, MAPPER_SHA)
    catalogue = json.loads(guard["pinned"](guard["CATALOGUE"], guard["CATALOGUE_PIN"]))["runtime_file_catalogue_reconstructed"]
    need(len(catalogue) == 152, "V854_RUNTIME_ROSTER")
    ntdll = ctypes.WinDLL(r"C:\Windows\System32\ntdll.dll", use_last_error=True)
    bases, paths, creation, enumeration_calls = loaded_images(mapper)
    allowed = {path_key(row["path"]) for row in catalogue}
    matches = [(address, path) for address, path in zip(bases, paths, strict=True) if path_key(path) in allowed]
    outside = [path for path in paths if path_key(path) not in allowed]
    proof = None
    issue = None
    try:
        need(bool(matches), "V854_EMPTY_KNOWN_MAPPING_SET")
        proof = mapper["bind_boot_image_backings"]([address for address, _ in matches],
                   [path for _, path in matches], {"runtime_sources": catalogue}, ntdll)
    except (OSError, ValueError) as error:
        issue = {"type": type(error).__name__, "stage": str(error)[:180]}
    record(HERE / "loaded_origin.child.actual.json", {
        "state": "MAPPED_OBSERVATION_RETURNED" if proof is not None and not outside and not AUDIT_OVERFLOW else "UNKNOWN",
        "issue": issue, "pid": os.getpid(), "created": creation, "mapped_count": len(paths),
        "mapped_outside_roster": outside, "mapped_backings": proof,
        "enumeration_and_birth_calls": enumeration_calls, "python_loaded_paths": current_python_sources(catalogue),
        "observed_code_open_candidates": CODE_OPENS, "observed_dll_requests": DLL_REQUESTS,
        "audit_overflow": AUDIT_OVERFLOW, "preflight_exit_code": exit_code}, 65536)
    return exit_code


def parent(guard, expected_sha):
    guard["HERE"] = HERE
    guard["__file__"] = str(Path(__file__).resolve())
    need(guard["main"](expected_sha) == 0, "V854_GUARD_SCOPE")
    path = HERE / "loaded_origin.child.actual.json"
    with path.open("rb", buffering=0) as stream:
        body = stream.read(65537)
    need(len(body) <= 65536, "V854_CHILD_RECEIPT_WIDTH")
    child_proof = json.loads(body)
    terminal_path = HERE / "fixture.terminal.actual.json"
    terminal_bytes = terminal_path.read_bytes()
    terminal = json.loads(terminal_bytes)
    need(child_proof["pid"] == terminal["birth"]["pid"] == terminal["terminal"]["pid"]
         and child_proof["created"] == terminal["birth"]["created"] == terminal["terminal"]["created"]
         and terminal["same_original_handle"] and terminal["original_close_returned"]
         and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["exit_code"] == 1,
         "V854_ORIGINAL_AND_RECEIPT_JOIN")
    proof = child_proof["mapped_backings"]
    complete = (child_proof["state"] == "MAPPED_OBSERVATION_RETURNED" and proof is not None
                and len(proof["objects"]) == child_proof["mapped_count"] and
                all(entry["same_ntstatus"] == 0 and entry["file_and_section_closed"] for entry in proof["objects"]))
    state = "PASS_R47_ORDINARY_MAPPED_IMAGE_BACKINGS" if complete else "UNKNOWN_NO_RETRY"
    record(HERE / "loaded_origin.joined.actual.json", {
        "state": state, "child": {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()},
        "original_terminal": {"path": str(terminal_path), "bytes": len(terminal_bytes),
                              "sha256": sha256(terminal_bytes).hexdigest()},
        "guard_state": "PASS_PROTECTED_PREFLIGHT_RUNTIME_ORIGINALS_HELD",
        "mapped_complete_at_observed_cut": complete, "ordinary_remaining": 0,
        "formal_starts": 0, "automatic_retries": 0}, 4096)
    print(state)
    return int(not complete)


if __name__ == "__main__":
    guard = load_defs(PRIOR, 6399, PRIOR_SHA)
    if len(sys.argv) == 4 and sys.argv[1] == "--child":
        raise SystemExit(child(guard))
    need(len(sys.argv) == 3 and sys.argv[1] == "--one-ordinary-fixture", "V854_ARGUMENTS")
    raise SystemExit(parent(guard, sys.argv[2]))
