"""Derive a non-formal, four-process V4 binding and argument seam probe."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
source = goal / "R56_DIRECT_LOADER_PROBE_V2" / "loader_probe.py"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "a0b27045fbed7b62da430e77be200f60df66747d07790e84a3333b79a8c2d9ba"
text = raw.decode("utf-8")

def once(old, new):
    global text
    assert text.count(old) == 1, old[:100]
    text = text.replace(old, new, 1)

once('"R56_ABI_CREATEFILE_SDDL_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd", 33280, "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"', '"R56_ABI_IMAGE_BACKING_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd", 34304, "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb"')
once('"R56_DIRECT_REBIND_COMPONENT_V1/root_provider.py", 54747, "c1f94aa35d99f41a68108e5e50951c8d7d8cde7ccbc2bd449a29e29218680515"', '"R56_READ_REQUEST_ACCOUNTING_V2/root_provider.py", 53784, "f9cf07d1c6658684cf3327a278db246c1ceb71624f3f531aea207a052bcdd740"')
once('"R56_DIRECT_REBIND_COMPONENT_V1/trusted_h.py", 61625, "7580a136c69613d2a8f308cd706b5a17ff86efb48d0f7dececaa51f9f80431dd"', '"R56_READ_REQUEST_ACCOUNTING_V2/trusted_h.py", 61041, "a3a604dbd8986c2b283517694f33ee4ed91fcbd07b1f950b1cd148f0d1e3c087"')
once('"R56_DIRECT_REBIND_COMPONENT_V1/targeted_validator.py", 78027, "57c654d2b9112bf3b5cd997ffafbb90c212c83deb07deabde54f95ce0e993b39"', '"R56_READ_REQUEST_ACCOUNTING_V2/targeted_validator.py", 78662, "6f9fa3efb03944ef734af07a948dd872cd804294c6f290cab69113d3ff674a8e"')
once('\n}\nassert len(sys.argv)', '\n    "driver_guard": ("R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/driver_import_guard.py", 1214, "7d97248e161ecb7eb7f3085571553855fee6d02961b33a44b3c1501fce1461bb")\n}\nassert len(sys.argv)')
once('sys.argv[1] in ("ROOT", "H", "L")', 'sys.argv[1] in ("ROOT", "H", "L", "W")')
once('"file_bridge_v2", "direct_sdk", role]', '"file_bridge_v2", "direct_sdk", "driver_guard", "L" if role == "W" else role]')
once('sdk = load("direct_sdk", "direct_sdk")\ntarget = load("_r56_probe_" + role, role)', 'sdk = load("direct_sdk", "direct_sdk")\ndriver_guard = load("driver_guard", "driver_guard")\ntarget = load("_r56_probe_" + role, "L" if role == "W" else role)')
once('"root": (abi, directory, files, sdk)}', '"root": (abi, directory, files, sdk), "driver_guard": driver_guard}')
once('if role in ("H", "L"):', 'if role in ("H", "L", "W"):')
once('assert "ctypes" not in sys.modules\n', '''class StopBeforeAdmission(Exception):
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
''')
once('ordinary unprotected local sources; pre/post hash is not continuous custody or mapped-image proof', 'four separate ordinary fixture probes; parser intercepted before admission; not a trusted loader or formal dispatch')
ast.parse(text)
with (here / "worker.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(text)
print("DERIVED_FIXTURE_AST_PASS")
