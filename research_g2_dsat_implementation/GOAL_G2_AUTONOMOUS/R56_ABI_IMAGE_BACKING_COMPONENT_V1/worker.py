"""Check direct section/view ownership and same-file NTSTATUS controls."""
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ABI = HERE / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb"
sys.path.insert(0, str(ABI.parent))
import g2_platform_abi as abi


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    saved, value = frame.snapshot(), frame.result
    frame.ack()
    return saved, value


assert len(abi.API_NAMES) == 53
for name, data in (("a.raw", b"fixed-A"), ("b.raw", b"fixed-B")):
    with (HERE / name).open("xb") as stream:
        stream.write(data)
fds, sections, views = [], [], []
try:
    invalid, _ = call(49, 0)
    assert invalid["raw_return"] == 0 and invalid["effect"] == 3 and invalid["last_error"] == 6
    for name in ("a.raw", "b.raw"):
        fd = os.open(str(HERE / name), os.O_RDONLY | os.O_BINARY)
        fds.append(fd)
        saved, section = call(52, msvcrt.get_osfhandle(fd))
        assert saved["effect"] == 2 and saved["handle_count"] == 1 and section == saved["handle0"]
        sections.append(section)
    for section in (sections[0], sections[0], sections[1]):
        saved, view = call(49, section)
        assert saved["return_kind"] == 5 and saved["effect"] == 4 and view != 0
        views.append(view)
    same, same_status = call(51, views[0], views[1])
    different, different_status = call(51, views[0], views[2])
    assert same["return_kind"] == 4 and same_status == 0
    assert different["raw_return"] == 0xC00000D4 and different_status < 0
finally:
    for view in reversed(views):
        assert call(50, view)[0]["raw_return"] == 1
    for section in reversed(sections):
        assert call(19, section)[0]["raw_return"] == 1
    for fd in reversed(fds):
        os.close(fd)
assert "ctypes" not in sys.modules
result = {"state": "PASS_SCOPED_COMPONENT", "same_ntstatus": same_status,
          "different_ntstatus_unsigned": different["raw_return"], "different_ntstatus_signed": different_status,
          "invalid_map_win32": invalid["last_error"], "views_unmapped": len(views),
          "sections_closed": len(sections), "source_fds_closed": len(fds),
          "ctypes_loaded": False, "formal_native_starts": 0,
          "scope_limit": "two data files in one process; no MEM_IMAGE, protected source or cross-process qualification"}
print(json.dumps(result), flush=True)
