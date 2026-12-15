"""Use one newly created fixture to check fixed flush and zero-seek calls."""
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BINARY = HERE / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
SHA = "3396b43d771db4596341bfd9398dc47b35dc60b5c2ef47f6fecd23decaf31e7e"
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == SHA
sys.path.insert(0, str(BINARY.parent))
import g2_platform_abi as abi


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    snapshot = frame.snapshot()
    frame.ack()
    return snapshot


assert len(abi.API_NAMES) == 45
assert abi.API_NAMES[43:] == ("FlushFileBuffers", "SetFilePointerExAbsoluteZero")
errors = {}
for op in (43, 44):
    result = call(op, 0)
    assert result["stage"] == 2 and result["raw_return"] == 0 and result["last_error"] == 6
    errors[str(op)] = {k: result[k] for k in ("stage", "raw_return", "last_error")}

fixture = HERE / "fixed7.raw"
fd = os.open(str(fixture), os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_BINARY, 0o600)
try:
    handle = msvcrt.get_osfhandle(fd)
    before = os.fstat(fd)
    assert os.write(fd, b"{\"z\":0}") == 7
    flush = call(43, handle)
    assert flush["raw_return"] == 1
    assert os.lseek(fd, 0, os.SEEK_CUR) == 7
    seek = call(44, handle)
    assert seek["raw_return"] == 1
    assert os.lseek(fd, 0, os.SEEK_CUR) == 0
    data = os.read(fd, 8)
    eof = os.read(fd, 1)
    after = os.fstat(fd)
    assert data == b"{\"z\":0}" and eof == b""
    assert (before.st_dev, before.st_ino) == (after.st_dev, after.st_ino)
    assert after.st_size == 7
finally:
    os.close(fd)

result = {
    "schema": "r56-flush-and-zero-seek-abi-component/1",
    "state": "PASS_SCOPED_COMPONENT", "binary_sha256": SHA,
    "invalid_handle": errors,
    "flush": {k: flush[k] for k in ("stage", "raw_return", "last_error")},
    "seek": {k: seek[k] for k in ("stage", "raw_return", "last_error")},
    "file": str(fixture), "fixture_bytes": 7,
    "fixture_sha256": hashlib.sha256(data).hexdigest(),
    "same_fd_dev_ino": True, "position_before": 7, "position_after": 0,
    "roundtrip_bytes_equal": True, "eof": True, "fixture_handle_closed": True,
    "formal_native_starts": 0,
    "scope_limit": "local fixture success, invalid-handle failures; no crash-durability or directory-flush proof",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result, ensure_ascii=True))
