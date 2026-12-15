"""Exercise frozen Driver main imports under the candidate L/W guard."""
import _sha2
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
paths = {
    "L": GOAL / "R56_DIRECT_HL_CANDIDATES_V3" / "l_direct_candidate.py",
    "DRIVER": Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests\test_dsat_runner_poison_classification.py"),
    "ABI": GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd",
    "MEMORY": GOAL / "R56_HL_DIRECT_NATIVE_COMPONENT_V3" / "r56_direct_memory.py",
    "NATIVE": GOAL / "R56_HL_DIRECT_NATIVE_COMPONENT_V3" / "r56_native_direct.py",
    "GUARD": HERE / "driver_import_guard.py",
}
expected = {"L": "4fbe2a39ddf3a756640bcc67139703e5978b7eb976f584733542d7293416beaf",
            "DRIVER": "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238",
            "ABI": "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            "MEMORY": "4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30",
            "NATIVE": "3c87bbf0840f622ec179426eb212760d5dd243ef037701a469fe488eacd75ea9",
            "GUARD": "7d97248e161ecb7eb7f3085571553855fee6d02961b33a44b3c1501fce1461bb"}
raw = {}
for key, path in paths.items():
    raw[key] = path.read_bytes()
    assert _sha2.sha256(raw[key]).hexdigest() == expected[key]
sys.path[:0] = [str(HERE), str(paths["ABI"].parent), str(paths["MEMORY"].parent)]
import g2_platform_abi as abi
import r56_native_direct as native
import driver_import_guard as guard_module

module = types.ModuleType("_r56_guard_candidate_l")
module.__file__ = str(paths["L"])
sys.modules[module.__name__] = module
exec(compile(raw["L"], module.__file__, "exec"), module.__dict__)
module._DIRECT_COMPONENTS = {"backend": abi, "native": native, "driver_guard": guard_module}
module.runtime()
module.read_bytes = lambda path: raw["DRIVER"] if str(path) == module.DRIVER else (_ for _ in ()).throw(ValueError("scope"))
subject = module.Subject.__new__(module.Subject)
subject.audit = object()
subject.assemble()
assert subject.module.main.__globals__ is subject.module.__dict__
assert subject.module.main.__code__.co_filename == module.DRIVER
assert subject.module.main.__builtins__["__import__"].__self__ is subject.driver_import_guard


class FixtureStop(RuntimeError):
    pass


def stop_before_inputs(*_args):
    raise FixtureStop("SYNTHETIC_STOP_BEFORE_INPUTS")


subject.module.verify_source_and_approval_inputs = stop_before_inputs
old_argv = sys.argv
try:
    sys.argv = [module.DRIVER, "--execution-lock", "synthetic-only"]
    try:
        subject.module.main()
        raise AssertionError("synthetic stop not reached")
    except FixtureStop as error:
        assert str(error) == "SYNTHETIC_STOP_BEFORE_INPUTS"
finally:
    sys.argv = old_argv
assert subject.driver_import_guard.hits == 1
assert subject.module.ctypes is subject.driver_import_guard.module
assert "ctypes" not in sys.modules and "_ctypes" not in sys.modules
try:
    subject.module.ctypes.WinDLL
    raise AssertionError("unexpected ctypes use accepted")
except RuntimeError as error:
    assert str(error).startswith("R56_DRIVER_CTYPES_USE_REFUSED:")
try:
    guard_module.DriverImportGuard(raw["DRIVER"] + b"x")
    raise AssertionError("altered Driver accepted")
except ValueError as error:
    assert str(error) == "R56_DRIVER_BYTES_REQUIRED"
result = {"state": "PASS_SCOPED_COMPONENT", "frozen_driver_sha256": expected["DRIVER"],
          "driver_main_original_code": True, "module_local_import_guard": True,
          "guarded_import_hits": subject.driver_import_guard.hits,
          "unexpected_ctypes_use_refused": True, "altered_driver_refused": True,
          "stopped_before_input_gate": True, "ctypes_loaded": False,
          "formal_native_starts": 0,
          "scope_limit": "one synthetic early-stop main invocation; no trace oracle or target test"}
print(json.dumps(result), flush=True)
