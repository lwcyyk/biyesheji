"""Non-formal per-role definitions/imports and current-process image census."""
import ast
import ctypes
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
runtime = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1")
project = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1")
sdk = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
targets = {"ROOT": (root / "root_provider.py", "e8de7eb6b18f6123715f3e5a06dd9a04ddbea99794fd79797b9e51f9dc15cff2"),
           "H": (root / "trusted_h.py", "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece"),
           "L": (root / "targeted_validator.py", "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf"),
           "SDK": (sdk, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"),
           "DRIVER": (project / "tests" / "test_dsat_runner_poison_classification.py", "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238")}
assert len(sys.argv) == 2 and sys.argv[1] in ("ROOT", "H", "L", "W")
role = sys.argv[1]
assert Path(sys.executable) == runtime / "python.exe"
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode


def load(label, run_runtime=False):
    path, expected = targets[label]
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    name = "_r56_census_" + label.lower()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    if run_runtime:
        module.runtime()
    return raw


if role == "ROOT":
    load("ROOT", True)
    load("SDK")
    load("H", True)
elif role == "H":
    load("H", True)
    load("ROOT", True)
    load("SDK")
elif role == "L":
    load("L", True)
    load("ROOT", True)
    load("SDK")
else:
    load("L", True)
    raw = load("DRIVER")
    driver_tree = ast.parse(raw)
    main = next(n for n in driver_tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    imports = [n for n in main.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    exec(compile(ast.Module(body=imports, type_ignores=[]), "<driver main imports only>", "exec"), {})

module_rows = []
for name, module in sorted(tuple(sys.modules.items())):
    origin = getattr(module, "__file__", None)
    if not isinstance(origin, str) or not Path(origin).is_absolute():
        continue
    path = Path(origin)
    try:
        size = path.stat().st_size
        issue = None
    except OSError as error:
        size, issue = None, type(error).__name__
    module_rows.append({"name": name, "path": str(path), "bytes": size, "issue": issue})

kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetCurrentProcess.argtypes, kernel.GetCurrentProcess.restype = [], ctypes.c_void_p
kernel.K32EnumProcessModules.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32)]
kernel.K32EnumProcessModules.restype = ctypes.c_int32
kernel.GetModuleFileNameW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint32]
kernel.GetModuleFileNameW.restype = ctypes.c_uint32
array, needed = (ctypes.c_void_p * 1024)(), ctypes.c_uint32()
if not kernel.K32EnumProcessModules(kernel.GetCurrentProcess(), array, ctypes.sizeof(array), ctypes.byref(needed)):
    raise ctypes.WinError(ctypes.get_last_error(), "module enumeration")
assert needed.value <= ctypes.sizeof(array) and needed.value % ctypes.sizeof(ctypes.c_void_p) == 0
images = []
for handle in array[:needed.value // ctypes.sizeof(ctypes.c_void_p)]:
    buffer = ctypes.create_unicode_buffer(32768)
    count = kernel.GetModuleFileNameW(handle, buffer, len(buffer))
    if not 0 < count < len(buffer):
        raise ctypes.WinError(ctypes.get_last_error(), "module image path")
    path = Path(buffer.value)
    try:
        size = path.stat().st_size
        issue = None
    except OSError as error:
        size, issue = None, type(error).__name__
    images.append({"path": str(path), "bytes": size, "issue": issue})
print(json.dumps({"schema": "r56-role-import-census/1", "state": "PASS_ROLE_IMPORT_CENSUS", "role": role,
                  "pid": os.getpid(), "executable": sys.executable, "sys_path": sys.path,
                  "modules": module_rows, "images": images,
                  "scope": "DEFINITIONS_AND_SELECTED_IMPORTS_ONLY", "formal_native_starts": 0,
                  "formal_main_called": False}, separators=(",", ":")))
