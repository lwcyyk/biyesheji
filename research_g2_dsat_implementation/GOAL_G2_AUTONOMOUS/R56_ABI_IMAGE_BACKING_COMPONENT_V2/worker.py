"""Compare this process's executable image with two file views."""
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ABI = HERE.parent / "R56_ABI_IMAGE_BACKING_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb"
sys.path.insert(0, str(ABI.parent))
import g2_platform_abi as abi


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    saved, value = frame.snapshot(), frame.result
    frame.ack()
    return saved, value


current = call(11)[1]
modules, used = bytearray(4096), bytearray(4)
enum, _ = call(30, current, modules, len(modules), used, 3)
assert enum["raw_return"] == 1
width = int.from_bytes(used, "little")
assert width % 8 == 0 and width <= len(modules)
image = None
for offset in range(0, width, 8):
    module = int.from_bytes(modules[offset:offset + 8], "little")
    buffer = bytearray(2048)
    saved, count = call(31, current, module, buffer, 1024)
    assert 0 < count < 1024
    path = bytes(buffer[:count * 2]).decode("utf-16-le")
    if path.casefold() == sys.executable.casefold():
        image = module
        break
assert image

mismatch = HERE / "mismatch.raw"
with mismatch.open("xb") as stream:
    stream.write(b"different-file")
fds, sections, views, frames = [], [], [], []
observation = {"state": "UNKNOWN", "same": None, "different": None}
try:
    for path in (Path(sys.executable), mismatch):
        fd = os.open(str(path), os.O_RDONLY | os.O_BINARY)
        fds.append(fd)
        frame = abi.Frame()
        frames.append(frame)
        abi.invoke(frame, 52, (msvcrt.get_osfhandle(fd),))
        saved = frame.snapshot()
        assert saved["effect"] == 2 and saved["handle0"]
        sections.append(saved["handle0"])
        frame.ack()
        frame = abi.Frame()
        frames.append(frame)
        abi.invoke(frame, 49, (sections[-1],))
        saved = frame.snapshot()
        assert saved["effect"] == 4 and saved["raw_return"]
        views.append(saved["raw_return"])
        frame.ack()
    same, signed_same = call(51, image, views[0])
    different, signed_different = call(51, image, views[1])
    observation.update(same={"raw": same["raw_return"], "signed": signed_same, "kind": same["return_kind"]},
                       different={"raw": different["raw_return"], "signed": signed_different,
                                  "kind": different["return_kind"]})
    if same["return_kind"] == 4 and signed_same == 0 and different["raw_return"] == 0xC00000D4:
        observation["state"] = "PASS_SCOPED_COMPONENT"
    else:
        observation["state"] = "FAIL_COMPARISON"
finally:
    observation["unmap_results"] = [call(50, view)[0]["raw_return"] for view in reversed(views)]
    observation["section_close_results"] = [call(19, handle)[0]["raw_return"] for handle in reversed(sections)]
    for fd in reversed(fds):
        os.close(fd)
    observation["fds_closed"] = len(fds)
observation.update(image_path=sys.executable, mapped_modules=width // 8,
                   ctypes_loaded="ctypes" in sys.modules, formal_native_starts=0,
                   scope_limit="self executable image and local synthetic mismatch; no independently held source or preinitialization continuity")
print(json.dumps(observation, ensure_ascii=True), flush=True)
