"""Write one fixed frame using the explicitly inherited server handle."""
import _winapi
import json
import os
import sys

handle = int(sys.argv[1])
print(json.dumps({"stage": "READY", "writer_pid": os.getpid()}), flush=True)
if sys.stdin.buffer.read(1) != b"R":
    raise SystemExit(2)
count, status = _winapi.WriteFile(handle, b"synthetic", False)
if count != 9 or status:
    raise SystemExit(3)
_winapi.CloseHandle(handle)
print(json.dumps({"stage": "SENT", "writer_pid": os.getpid(), "bytes": count}), flush=True)
