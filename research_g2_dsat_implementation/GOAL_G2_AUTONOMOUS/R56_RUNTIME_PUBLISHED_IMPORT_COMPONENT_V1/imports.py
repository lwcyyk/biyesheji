"""Exercise imports and module definitions in an unprotected research copy."""
import ctypes
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parent
tree = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1")
source_root = base / "R56_PROTECTED_RUNTIME_REBIND_CANDIDATE_V1"
targets = [("root", source_root / "root_provider.py", "60e545bd5d881ca73664349fe594ea486a25beb48cb4ab7a291707b10a68877b"),
           ("host", source_root / "trusted_h.py", "98056d3dc54ee690abf8af421308850224d5bf464830c2706fab569123af1326"),
           ("validator", source_root / "targeted_validator.py", "5900d55cb12b9fa0ce5a631131fe2d4a7f21f476c485539a2b215df5aa507f21"),
           ("sdk", Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py"),
            "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d")]
assert Path(sys.executable) == tree / "python.exe"
assert sys.flags.isolated and sys.flags.no_site and sys.flags.utf8_mode and sys.dont_write_bytecode

for label, path, expected in targets:
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    name = "_r56_runtime_fixture_" + label
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    if label != "sdk":
        module.runtime()
        assert module.PYTHON == r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe"
    if label == "host":
        assert module.VALIDATOR_SHA == "5900d55cb12b9fa0ce5a631131fe2d4a7f21f476c485539a2b215df5aa507f21"

assert hashlib.sha256(b"abc").hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
assert "_ctypes" in sys.modules
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetModuleHandleW.argtypes = [ctypes.c_wchar_p]
kernel.GetModuleHandleW.restype = ctypes.c_void_p
kernel.GetModuleFileNameW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint32]
kernel.GetModuleFileNameW.restype = ctypes.c_uint32
handle = kernel.GetModuleHandleW("libffi-8.dll")
assert handle
buffer = ctypes.create_unicode_buffer(32768)
length = kernel.GetModuleFileNameW(handle, buffer, len(buffer))
assert 0 < length < len(buffer)
ffi = Path(buffer.value)
assert ffi == tree / "DLLs" / "libffi-8.dll"

allowed = {str(path).casefold() for _, path, _ in targets}
modules = []
outside = []
for name, module in sorted(sys.modules.items()):
    origin = getattr(getattr(module, "__spec__", None), "origin", None)
    if not isinstance(origin, str) or origin in ("built-in", "frozen"):
        continue
    path = Path(origin)
    if not path.is_absolute():
        continue
    try:
        path.relative_to(tree)
        location = "STAGED_TREE"
    except ValueError:
        location = "TARGET_SOURCE" if str(path).casefold() in allowed else "OUTSIDE"
        if location == "OUTSIDE":
            outside.append({"module": name, "origin": str(path)})
    modules.append({"name": name, "origin": str(path), "location": location})
assert not outside
print(json.dumps({"schema": "r56-runtime-import-fixture/1", "state": "PASS_RUNTIME_IMPORT_FIXTURE",
    "sys_path": sys.path, "modules": modules, "outside": outside,
    "ctypes_origin": sys.modules["_ctypes"].__file__, "ffi_image": str(ffi),
    "sha256_backend": hashlib.sha256.__module__, "formal_native_starts": 0,
    "root_main_called": False, "host_main_called": False, "validator_main_called": False},
    separators=(",", ":")))
