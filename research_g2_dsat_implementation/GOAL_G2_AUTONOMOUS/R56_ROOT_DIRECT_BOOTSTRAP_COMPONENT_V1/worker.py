"""Synthetic child for direct ROOT manifest-digest bootstrap."""
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ABI = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
sys.path[:0] = [str(HERE), str(ABI.parent)]
import g2_platform_abi as abi
from root_bootstrap_direct import read_manifest_bootstrap


class Refusal(RuntimeError):
    pass


def need(value, code):
    if not value:
        raise Refusal(code)


class AfterNative:
    Frame = abi.Frame

    @staticmethod
    def invoke(frame, opcode, args):
        abi.invoke(frame, opcode, args)
        raise MemoryError("SYNTHETIC_AFTER_NATIVE_RETURN")


counter, events, pending = {"calls": 0, "read_bytes": 0}, [], {}
result = {"mode": sys.argv[1]}
try:
    digest, proof = read_manifest_bootstrap(counter, events,
        AfterNative if sys.argv[1] == "after_native" else abi, need, sys.stdin, pending)
    result.update(state="PASS", digest=digest, proof=proof, stdin_closed=sys.stdin.closed)
except BaseException as error:
    try:
        position = os.lseek(0, 0, os.SEEK_CUR)
    except OSError:
        position = None
    frame = pending.get("frame")
    result.update(state="REFUSED" if isinstance(error, Refusal) else "UNKNOWN",
                  error_type=type(error).__name__, error=str(error), position=position,
                  pending_state=pending.get("state"), retained_frame=None if frame is None else frame.snapshot())
result.update(counter=counter, events=events, ctypes_loaded="ctypes" in sys.modules)
print(json.dumps(result, ensure_ascii=True), flush=True)
