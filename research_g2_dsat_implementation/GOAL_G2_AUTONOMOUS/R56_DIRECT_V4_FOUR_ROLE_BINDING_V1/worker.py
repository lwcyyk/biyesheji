"""Isolated source-bound loader probe; this file cannot dispatch formal work."""
import _sha2
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
specs = {
    "abi": ("R56_ABI_IMAGE_BACKING_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd", 34304, "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb"),
    "r56_direct_memory": ("R56_HL_DIRECT_NATIVE_COMPONENT_V3/r56_direct_memory.py", 4525, "4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30"),
    "r56_descriptor": ("R56_DESCRIPTOR_PARSE_COMPONENT_V1/r56_descriptor.py", 1832, "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9"),
    "file_facade": ("R56_DIRECT_FILE_FACADE_COMPONENT_V2/file_facade.py", 6655, "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1"),
    "process_facade": ("R56_DIRECT_PROCESS_FACADE_COMPONENT_V2/process_facade.py", 7263, "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479"),
    "r56_native_direct": ("R56_HL_DIRECT_NATIVE_COMPONENT_V3/r56_native_direct.py", 8246, "3c87bbf0840f622ec179426eb212760d5dd243ef037701a469fe488eacd75ea9"),
    "h_bootstrap_direct": ("R56_H_DIRECT_BOOTSTRAP_COMPONENT_V1/h_bootstrap_direct.py", 1998, "5b7a5bbedfabfc2eef58c827566928ba53d73500e1e8c1f291b0948a0b52756c"),
    "root_bootstrap_direct": ("R56_ROOT_DIRECT_BOOTSTRAP_COMPONENT_V1/root_bootstrap_direct.py", 2659, "8a1143e8607ba2eb025f23a35808b0a87cae3f672e5cad7b080cf40d6f729cd3"),
    "directory_recovery": ("R56_DIRECTORY_RECOVERY_COMPONENT_V1/directory_recovery.py", 6118, "64fcae8cd67125187cb21752287ed7274d5167dbd8726e928aae5831eb318d6d"),
    "file_bridge_v2": ("R56_FILE_RECOVERY_COMPONENT_V2/file_bridge_v2.py", 5318, "6e84a71c177292e06ed4cbc9a2610158af597ae0cadc930c56396fa64d723454"),
    "direct_sdk": ("R56_DIRECT_SDK_COMPONENT_V9/direct_sdk.py", 18695, "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"),
    "ROOT": ("R56_READ_REQUEST_ACCOUNTING_V2/root_provider.py", 53784, "f9cf07d1c6658684cf3327a278db246c1ceb71624f3f531aea207a052bcdd740"),
    "H": ("R56_READ_REQUEST_ACCOUNTING_V2/trusted_h.py", 61041, "a3a604dbd8986c2b283517694f33ee4ed91fcbd07b1f950b1cd148f0d1e3c087"),
    "L": ("R56_READ_REQUEST_ACCOUNTING_V2/targeted_validator.py", 78662, "6f9fa3efb03944ef734af07a948dd872cd804294c6f290cab69113d3ff674a8e"),
    "driver_guard": ("R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/driver_import_guard.py", 1214, "7d97248e161ecb7eb7f3085571553855fee6d02961b33a44b3c1501fce1461bb")
}
assert len(sys.argv) == 2 and sys.argv[1] in ("ROOT", "H", "L", "W")
role = sys.argv[1]
events = []


def read_locked_shape(key):
    relative, expected_length, expected_hash = specs[key]
    path = GOAL / relative
    with path.open("rb", buffering=0) as stream:
        before = os.fstat(stream.fileno())
        data = stream.read(expected_length + 1)
        after = os.fstat(stream.fileno())
    identity_before = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
    identity_after = (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
    assert identity_before == identity_after and len(data) == expected_length
    assert _sha2.sha256(data).hexdigest() == expected_hash
    events.append({"key": key, "bytes": len(data), "read_requested": expected_length + 1,
                   "explicit_calls": 5, "sha256": expected_hash})
    return data


keys = ["abi", "r56_direct_memory", "r56_descriptor", "file_facade", "process_facade",
        "r56_native_direct", "h_bootstrap_direct", "root_bootstrap_direct", "directory_recovery",
        "file_bridge_v2", "direct_sdk", "driver_guard", "L" if role == "W" else role]
source = {key: read_locked_shape(key) for key in keys}
abi_path = GOAL / specs["abi"][0]
spec = importlib.util.spec_from_file_location("g2_platform_abi", str(abi_path))
assert spec is not None and spec.loader is not None
abi = importlib.util.module_from_spec(spec)
sys.modules["g2_platform_abi"] = abi
spec.loader.exec_module(abi)
assert read_locked_shape("abi") == source["abi"]


def load(name, key):
    module = types.ModuleType(name)
    module.__file__ = str(GOAL / specs[key][0])
    sys.modules[name] = module
    exec(compile(source[key], module.__file__, "exec"), module.__dict__)
    return module


memory = load("r56_direct_memory", "r56_direct_memory")
load("r56_descriptor", "r56_descriptor")
load("file_facade", "file_facade")
load("process_facade", "process_facade")
native_bridge = load("r56_native_direct", "r56_native_direct")
h_bootstrap = load("h_bootstrap_direct", "h_bootstrap_direct")
root_bootstrap = load("root_bootstrap_direct", "root_bootstrap_direct")
directory = load("directory_recovery", "directory_recovery")
files = load("file_bridge_v2", "file_bridge_v2")
sdk = load("direct_sdk", "direct_sdk")
driver_guard = load("driver_guard", "driver_guard")
target = load("_r56_probe_" + role, "L" if role == "W" else role)
try:
    target.main([])
    raise AssertionError("unbound target accepted")
except RuntimeError as error:
    assert str(error) == "DIRECT_COMPONENTS_UNQUALIFIED"
components = {"backend": abi, "memory": memory, "native": native_bridge,
              "bootstrap": h_bootstrap, "root_bootstrap": root_bootstrap,
              "root": (abi, directory, files, sdk), "driver_guard": driver_guard}
target._DIRECT_COMPONENTS = components
target.runtime()
assert isinstance(target.ctypes, memory._DirectMemory) and target.ctypes.backend is abi
probe = {"role": role, "unbound_entry_refused": True, "runtime_bound": True}


class Budget:
    def __init__(self):
        self.used = {"win32": 0, "read_bytes": 0, "pipe_hint": 0}
        self.limits = {"win32": 1024, "handles": 16, "raw_stream_bytes": 65536}
        self.hard_deadline = self.read_deadline = time.monotonic() + 30

    def admit(self):
        assert time.monotonic() < self.hard_deadline

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


if role in ("H", "L", "W"):
    budget = Budget()
    native = target.Native(budget, {"_capacity": {"successor_native_cleanup_reserve": 128}})
    reader, writer = native.pipe(4096)
    count = target.ctypes.c_uint32()
    native.good("WriteFile", writer, b"loader!", 7, target.ctypes.byref(count), None)
    assert count.value == 7
    output = bytearray()
    assert native.drain(reader, output) and output == b"loader!"
    native.close(writer)
    assert not native.drain(reader, output) and native.stream_eof[reader]
    native.close(reader)
    assert not native.handles and not native.native_return_slots and not native.ownership_unknown
    probe.update(pipe_roundtrip=True, eof=True, handles_after=0, budget=budget.used)
else:
    assert target.ctypes.sizeof(target.ctypes.c_void_p) == 8
    assert target._DIRECT_COMPONENTS is components
    probe.update(pointer_bytes=8, formal_main_invoked=False)

class StopBeforeAdmission(Exception):
    pass


class ParserStop:
    def __init__(self, *args, **kwargs):
        pass
    def add_argument(self, *args, **kwargs):
        return None
    def add_mutually_exclusive_group(self, **kwargs):
        return self
    def parse_args(self, argv):
        assert argv == forwarded
        raise StopBeforeAdmission("FIXTURE_ONLY_BEFORE_ADMISSION")


forwarded = {
    "ROOT": ["--manifest", "fixture-manifest", "--manifest-sha256", "0" * 64],
    "H": ["--master-policy", "fixture-master", "--root-ticket", "fixture-ticket", "--root-digest-stdin"],
    "L": ["--mode", "launcher", "--policy", "fixture-policy", "--selector", "R52-14x20"],
    "W": ["--mode", "worker", "--policy", "fixture-policy", "--selector", "R52-14x20", "--bootstrap-handle", "42"],
}[role]
original_runtime = target.runtime
def runtime_and_parser_stop():
    original_runtime()
    if role == "ROOT":
        target.argparse = types.SimpleNamespace(ArgumentParser=ParserStop)
target.runtime = runtime_and_parser_stop
if role != "ROOT":
    target.parser = ParserStop
try:
    target.main(forwarded)
    raise AssertionError("FIXTURE_REACHED_ADMISSION")
except StopBeforeAdmission as error:
    assert str(error) == "FIXTURE_ONLY_BEFORE_ADMISSION"
probe.update(bound_main_reached_parser=True, forwarded_arguments=forwarded,
             admission_called=False, work_called=False)
assert "ctypes" not in sys.modules


def native_call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    saved = frame.snapshot()
    frame.ack()
    return saved


current = native_call(11)["raw_return"]
modules, needed = bytearray(4096), bytearray(4)
enumerated = native_call(30, current, modules, len(modules), needed, 3)
assert enumerated["raw_return"] == 1
required_bytes = int.from_bytes(needed, "little")
assert required_bytes % 8 == 0 and required_bytes <= len(modules)
images = []
for offset in range(0, required_bytes, 8):
    handle = int.from_bytes(modules[offset:offset + 8], "little")
    raw_path = bytearray(2048)
    saved = native_call(31, current, handle, raw_path, 1024)
    width = saved["raw_return"]
    assert 0 < width < 1024
    path = bytes(raw_path[:width * 2]).decode("utf-16-le")
    try:
        size = os.stat(path).st_size
        state = "METADATA_ONLY"
    except OSError:
        size, state = None, "UNKNOWN"
    images.append({"path": path, "bytes": size, "state": state})
image_observation = {"count": len(images), "native_calls": 2 + len(images),
                     "explicit_buffer_requests": 4100 + len(images) * 2048, "images": images}
origins = sorted({str(getattr(getattr(module, "__spec__", None), "origin", ""))
                  for module in tuple(sys.modules.values()) if module is not None and
                  getattr(getattr(module, "__spec__", None), "origin", None) not in (None, "built-in", "frozen")})
result = {"schema": "r56-isolated-direct-loader-probe/1", "state": "PASS_SCOPED_COMPONENT",
          "probe": probe, "events": events, "explicit_source_calls": sum(e["explicit_calls"] for e in events),
          "explicit_source_read_requested": sum(e["read_requested"] for e in events),
          "loaded_module_origins": origins, "image_observation": image_observation,
          "ctypes_loaded": False, "formal_native_starts": 0,
          "scope_limit": "four separate ordinary fixture probes; parser intercepted before admission; not a trusted loader or formal dispatch"}
print(json.dumps(result, ensure_ascii=True), flush=True)
