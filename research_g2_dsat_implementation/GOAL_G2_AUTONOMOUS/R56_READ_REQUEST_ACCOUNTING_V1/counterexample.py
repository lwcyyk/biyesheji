"""Observe V3 source-read accounting with a seven-byte in-memory file."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

here = Path(__file__).resolve().parent
source = here.parent / "R56_DIRECT_COMPONENT_SCOPE_V3"
specs = (("trusted_h.py", "5d2dc350ac3460dc7edfb061d2c824c4b5c36fa74fde8b4052fc6e3e68633f90"),
         ("targeted_validator.py", "2faf3a2d3609e241989f12ae5b6f909c3e5dda5d749e00ef226cf7adba42029e"))

class FakeStream:
    def __init__(self, failure):
        self.failure, self.requests, self.closed = failure, [], False
    def read(self, requested):
        self.requests.append(requested)
        if self.failure:
            raise OSError("SYNTHETIC_READ_FAILURE")
        return b"1234567"[:requested]
    def close(self):
        self.closed = True

class FakePath:
    def __init__(self, stream):
        self.stream = stream
    def stat(self):
        return types.SimpleNamespace(st_mode=stat.S_IFREG, st_size=7, st_dev=1, st_ino=2, st_mtime_ns=3)
    def open(self, *args, **kwargs):
        return self.stream

rows = []
for name, expected in specs:
    raw = (source / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    for failure in (False, True):
        module = types.ModuleType("_r56_read_counter_" + name.replace(".", "_") + str(failure))
        module.__file__ = str(source / name)
        sys.modules[module.__name__] = module
        exec(compile(raw, module.__file__, "exec"), module.__dict__)
        stream = FakeStream(failure)
        module.stat = stat
        module.io_call = lambda operation, action, *args, **kwargs: action(*args, **kwargs)
        if name == "trusted_h.py":
            module.IO_STATE = {"calls": 0, "read_bytes": 0, "budget": None}
            module.safe_path = lambda *args, **kwargs: FakePath(stream)
            call = lambda: module.bounded_read("fixture", maximum=7)
            counter = lambda: module.IO_STATE["read_bytes"]
        else:
            module.PRE_IO, module.ACTIVE_BUDGET = {"calls": 0, "read_bytes": 0}, None
            module.checked_path = lambda *args, **kwargs: FakePath(stream)
            call = lambda: module.read_bytes("fixture", maximum=7)
            counter = lambda: module.PRE_IO["read_bytes"]
        try:
            returned = call()
            assert not failure and returned == b"1234567"
            state = "RETURNED"
        except OSError as error:
            assert failure and str(error) == "SYNTHETIC_READ_FAILURE"
            state = "RAISED"
        assert stream.requests == [8] and stream.closed
        charged = counter()
        assert charged == (0 if failure else 7)
        rows.append({"source": name, "outcome": state, "requested": 8,
                     "returned": None if failure else 7, "charged": charged,
                     "stream_close_confirmed": stream.closed})
result = {"schema": "r56-read-request-accounting-counterexample/1", "state": "COUNTEREXAMPLE_CONFIRMED",
          "rows": rows, "formal_native_starts": 0,
          "scope_limit": "actual Python source functions with synthetic in-memory stream; no filesystem read or formal execution"}
with (here / "counterexample_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "rows": len(rows)}))
