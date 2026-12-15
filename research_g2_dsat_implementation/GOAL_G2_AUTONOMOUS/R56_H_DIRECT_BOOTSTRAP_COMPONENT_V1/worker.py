"""Synthetic child for the H direct bootstrap component."""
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
from h_bootstrap_direct import read_root_digest


class Refusal(RuntimeError):
    pass


def require(value, code):
    if not value:
        raise Refusal(code)


class AfterNative:
    Frame = abi.Frame

    @staticmethod
    def invoke(frame, opcode, args):
        abi.invoke(frame, opcode, args)
        raise MemoryError("SYNTHETIC_AFTER_NATIVE_RETURN")


calls, state = [], {"calls": 0, "read_bytes": 0}


def io_call(name, function, *args):
    state["calls"] += 1
    calls.append(name)
    return function(*args)


result = {"mode": sys.argv[1]}
try:
    digest = read_root_digest(state, io_call, AfterNative if sys.argv[1] == "after_native" else abi,
                              require, sys.stdin)
    result.update(state="PASS", digest=digest, bootstrap=state["bootstrap"], stdin_closed=sys.stdin.closed)
except BaseException as error:
    try:
        position = os.lseek(0, 0, os.SEEK_CUR)
    except OSError:
        position = None
    frame = state.get("bootstrap_native_frame")
    result.update(state="REFUSED" if isinstance(error, Refusal) else "UNKNOWN",
                  error_type=type(error).__name__, error=str(error), position=position,
                  native_state=state.get("bootstrap_native_state"),
                  retained_frame=None if frame is None else frame.snapshot())
result.update(io_calls=state["calls"], read_bytes=state["read_bytes"], calls=calls,
              ctypes_loaded="ctypes" in sys.modules,
              native_calls=state.get("bootstrap_native_calls", 0))
print(json.dumps(result, ensure_ascii=True), flush=True)
