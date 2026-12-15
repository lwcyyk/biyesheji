"""Compare direct file operations to the frozen SDK on the same handles."""
import ctypes
import hashlib
import json
from pathlib import Path
import sys
import threading
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
ABI = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PARSER = GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
expected = {SDK: "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d",
            ABI: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            PARSER: "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent)]
import g2_platform_abi as abi
from file_facade import FileFacade, DirectFileError

sdk = types.ModuleType("_r56_file_compare_sdk")
sdk.__file__ = str(SDK)
sys.modules[sdk.__name__] = sdk
exec(compile(SDK.read_bytes(), str(SDK), "exec"), sdk.__dict__)


class Budget:
    def __init__(self):
        self.events, self.live_handles, self.peak_handles, self.retained = [], 0, 0, []
        self._lock = threading.RLock()

    def charge(self, operation, **kwargs):
        self.events.append({"operation": operation, **kwargs})

    def creation(self, kind):
        assert kind in ("files", "directories")

    def hold(self):
        self.live_handles += 1
        self.peak_handles = max(self.peak_handles, self.live_handles)

    def released(self):
        self.live_handles -= 1


class FailAfterWrite:
    Frame = abi.Frame

    @staticmethod
    def invoke(frame, opcode, args):
        abi.invoke(frame, opcode, args)
        if opcode == 23:
            raise MemoryError("SYNTHETIC_FILE_WRITE_RETURN")


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    result = frame.snapshot()
    frame.ack()
    return result


sdk_budget, direct_budget = Budget(), Budget()
api, direct = sdk.Win32(sdk_budget), FileFacade(abi, direct_budget)
path = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "fixture_写入.raw"
with api.open(path, 0x80020080, share=1) as handle:
    sdk_identity = api.identity(handle, path)
    direct_identity = direct.identity(handle.value, path)
    assert direct_identity == sdk_identity
    api.source_end_identity(handle, sdk_identity)
    direct.source_end_identity(handle.value, direct_identity)
    sdk_descriptor, direct_descriptor = api.descriptor(handle), direct.descriptor(handle.value)
    assert sdk_descriptor == direct_descriptor
    sdk_raw = api.read(handle, 7)
    assert api.read(handle, 1) == b""
    assert call(44, handle.value)["raw_return"] == 1
    assert direct.read(handle.value, 7) == sdk_raw == b'{"z":0}'
    assert direct.read(handle.value, 1) == b""

    primary, impersonation = ctypes.c_void_p(), ctypes.c_void_p()
    assert api.OpenProcessToken(api.GetCurrentProcess(), 0x0A, ctypes.byref(primary))
    with sdk.OwnedHandle(api, primary.value, "test_primary") as source:
        assert api.DuplicateTokenEx(source.value, 8, None, 1, 2, ctypes.byref(impersonation))
        with sdk.OwnedHandle(api, impersonation.value, "test_identification") as subject:
            sdk_access = api.allowed_mask(sdk_descriptor["raw"], subject)
            direct_access = direct.allowed_mask(handle.value, direct_descriptor["raw"], subject.value)
            assert sdk_access == direct_access
            mismatch = bytearray(direct_descriptor["raw"])
            mismatch[-1] ^= 1
            try:
                direct.allowed_mask(handle.value, bytes(mismatch), subject.value)
                raise AssertionError("descriptor mismatch accepted")
            except DirectFileError as error:
                assert error.reason == "FILE_ACCESS_CHECK_UNKNOWN" and error.record["access_reason"] == 2
                assert len(direct.pending) == 1 and direct.pending[0]["state"] == "RETURNED"

output = HERE / "write_fixture.raw"
with api.open(output, 0xC0020080, create=True, sddl="D:P(A;;FA;;;OW)") as handle:
    direct.write(handle.value, b"fixed7!")
    direct.flush(handle.value)
    assert call(44, handle.value)["raw_return"] == 1
    assert direct.read(handle.value, 7) == b"fixed7!"
    assert direct.read(handle.value, 1) == b""
    assert direct.identity(handle.value, output) == api.identity(handle, output)

fault_path = HERE / "fault_fixture.raw"
fault = FileFacade(FailAfterWrite, direct_budget)
with api.open(fault_path, 0xC0020080, create=True, sddl="D:P(A;;FA;;;OW)") as handle:
    try:
        fault.write(handle.value, b"fault7!")
        raise AssertionError("missing write fault")
    except MemoryError as error:
        assert str(error) == "SYNTHETIC_FILE_WRITE_RETURN"
    row = fault.pending[0]
    saved = row["frame"].snapshot()
    assert row["state"] == "CALL_DISPATCHING" and saved["stage"] == 2
    assert saved["raw_return"] == 1 and saved["raw_transferred"] == 7
    assert call(44, handle.value)["raw_return"] == 1
    assert direct.read(handle.value, 7) == b"fault7!"
    row["frame"].ack()
assert sdk_budget.live_handles == 0 and not sdk_budget.retained
assert len(direct.pending) == 1 and direct.pending[0]["saved"]["access_reason"] == 2
assert sum(direct.completed.values()) > 0

result = {"schema": "r56-direct-file-facade-comparison/1", "state": "PASS_SCOPED_COMPONENT",
          "source_sha256": hashlib.sha256((HERE / "file_facade.py").read_bytes()).hexdigest(),
          "same_handle_identity": direct_identity, "same_handle_identity_equal": True,
          "same_handle_descriptor_equal": True, "same_handle_access_mask": direct_access,
          "sdk_access_mask": sdk_access, "same_handle_read_equal": True,
          "descriptor_mismatch_refused": True, "write_roundtrip": True,
          "write_fault_original": "UNKNOWN", "write_fault_saved_bytes": saved["raw_transferred"],
          "write_fault_retried": False, "all_sdk_handles_closed": True,
          "sdk_events": sdk_budget.events, "direct_events": direct_budget.events,
          "formal_native_starts": 0,
          "scope_limit": "same-handle synthetic files; reference imports ctypes; protected role and full SDK integration remain open"}
with (HERE / "compare_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "same_handle_access_mask": direct_access,
                  "write_fault_original": result["write_fault_original"]}))
