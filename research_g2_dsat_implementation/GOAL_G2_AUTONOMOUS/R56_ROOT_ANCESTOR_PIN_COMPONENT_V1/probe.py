"""Sample and pin existing ROOT ancestors with the candidate SDK methods."""
import datetime
import hashlib
import importlib.util
import json
import os
import sys
import time
import types
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parent
source = base / "R56_BOUNDED_INITIAL_READ_CANDIDATE_V2" / "root_provider.py"
sdk = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
target = base / "R56_ROOT_QUALIFICATION_V1"
output = here / "actual.json"
assert not output.exists()
assert hashlib.sha256(source.read_bytes()).hexdigest() == "9844feabb5b36698d974e91101f1ae6f24a0694903575627ecc53b90490f7ea5"
sdk_raw = sdk.read_bytes()
assert len(sdk_raw) == 187148 and hashlib.sha256(sdk_raw).hexdigest() == "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
spec = importlib.util.spec_from_file_location("_r56_ancestor_fixture", source)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
module.runtime()
assert sys.executable == module.PYTHON and os.name == "nt" and str(target) == module.ROOT

limits = {key: 10000 for key in ("io", "win32", "clocks", "control", "directories", "pipe_hint")}
limits.update(read_bytes=33554432, payload=2097152, handles=16)
budget = module.RootBudget(limits, time.monotonic())
counter = {"calls": 0, "read_bytes": 0}
native = types.SimpleNamespace(handles=set(), calls={})
protection = module.Protection.__new__(module.Protection)
protection.sdk = module.loaded(sdk_raw, sdk, "_r56_ancestor_fixture_sdk_" + str(os.getpid()))
protection.ledger = module.Bridge(budget, counter, native, {"handles": 16})
protection.api = protection.sdk.Win32(protection.ledger)
protection.pins, protection.directories, protection.parent_objects = [], {}, {}
discovery_handle = None
result = {"schema": "r56-root-ancestor-sample/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "scope": "EXISTING_PARENTS_METADATA_ONLY", "target": str(target),
          "discovery": [], "pinned": [], "formal_native_starts": 0,
          "target_created": False, "credentials_read": 0, "acl_changes": 0}
try:
    result["target_absent_before"] = not target.exists()
    if not result["target_absent_before"]:
        raise RuntimeError("TARGET_ALREADY_EXISTS")
    parents = list(reversed(target.parents))
    for path in parents:
        discovery_handle = protection.api.open(path, 0x120081, directory=True, share=3)
        facts = protection.api.identity(discovery_handle, path, directory=True)
        protection.parent_objects[str(path)] = facts["identity"]
        result["discovery"].append({"path": str(path), "facts": facts})
        discovery_handle.close()
        discovery_handle = None
    protection.ancestors(target)
    if len(protection.pins) != len(parents):
        raise RuntimeError("PARENT_PIN_COUNT")
    for path in parents:
        handle, first = protection.directories[str(path)]
        again = protection.api.identity(handle, path, directory=True)
        if first["identity"] != again["identity"] or first["identity"] != protection.parent_objects[str(path)]:
            raise RuntimeError("PARENT_PIN_IDENTITY_CHANGED")
        result["pinned"].append({"path": str(path), "first": first, "again": again})
    result["target_absent_after"] = not target.exists()
    result["state"] = "PASS" if result["target_absent_after"] else "TARGET_APPEARED"
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error), "winerror": getattr(error, "winerror", None)}
finally:
    result["close_issues"] = []
    cleanup = ([discovery_handle] if discovery_handle is not None else []) + list(reversed(protection.pins))
    for handle in cleanup:
        if handle is not None and not handle.closed:
            try:
                handle.close(tail=True)
            except BaseException as error:
                result["close_issues"].append({"name": handle.name, "issue": str(error)})
    result["budget"] = dict(budget.used)
    result["counter"] = dict(counter)
    result["sdk_events"] = list(protection.ledger.events)
    result["tracked_live_handles"] = protection.ledger.live_handles
    result["tracked_retained_handles"] = len(protection.ledger.retained)
    if result["close_issues"] or protection.ledger.live_handles or protection.ledger.retained:
        result["state"] = "UNKNOWN_CLOSE"
with output.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps(result, separators=(",", ":")))
