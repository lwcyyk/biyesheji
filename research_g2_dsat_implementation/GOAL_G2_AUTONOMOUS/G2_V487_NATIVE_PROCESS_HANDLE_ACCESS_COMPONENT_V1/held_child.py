"""One bounded local process used for a process-object access check."""
import json
import os
import sys

print(json.dumps({"state": "READY", "pid": os.getpid()}), flush=True)
raise SystemExit(0 if sys.stdin.buffer.read(1) == b"Q" else 2)
