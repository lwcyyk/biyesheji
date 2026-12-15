"""Exercise the published R56 digest bootstrap without invoking role main."""
import _sha2
import json
import os
from pathlib import Path
import sys
import types

BASE = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
SCOPE = BASE / "G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1/scope.json"


def locked(path, length, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(length + 1)
    if len(raw) != length or _sha2.sha256(raw).hexdigest() != digest:
        raise ValueError("COMPONENT_LOCKED_INPUT")
    return raw


def main():
    if len(sys.argv) != 2 or not (sys.flags.isolated and sys.flags.no_site and
                                  sys.dont_write_bytecode and sys.flags.utf8_mode):
        raise ValueError("COMPONENT_FLAGS_OR_ARGUMENTS")
    raw = locked(SCOPE, 39527, "0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a")
    scope = json.loads(raw)
    runtime = Path(scope["interpreter"]["path"]).parent
    loader = scope["loader"]
    if Path(sys.executable) != Path(scope["interpreter"]["path"]) or tuple(map(Path, sys.path)) != (
            runtime / "DLLs", runtime / "Lib", runtime):
        raise ValueError("COMPONENT_INTERPRETER_SOURCE")
    body = locked(Path(loader["path"]), loader["bytes"], loader["sha256"])
    module = types.ModuleType("_r56_v490_protected_loader")
    module.__file__ = loader["path"]
    sys.modules[module.__name__] = module
    exec(compile(body, module.__file__, "exec"), module.__dict__)
    if module._QUALIFIED_LOADER_READY is not False:
        raise ValueError("COMPONENT_FORMAL_GATE_CHANGED")
    target, charge = module.prepare("ROOT")
    target.runtime()
    backend = target._DIRECT_COMPONENTS["backend"]
    indices = {name: i for i, name in enumerate(backend.API_NAMES)}

    def call(name, *args):
        frame = backend.Frame()
        backend.invoke(frame, indices[name], args)
        saved = frame.snapshot()
        if saved["stage"] != 2 or not saved["raw_return"]:
            raise ValueError("COMPONENT_PROCESS_QUERY")
        frame.ack()
        return saved["raw_return"]

    current = call("GetCurrentProcess")
    time_parts = [bytearray(8) for _ in range(4)]
    call("GetProcessTimes", current, *time_parts)
    created = str(int.from_bytes(time_parts[0], "little"))
    counter = {"calls": charge["io"], "read_bytes": charge["read_bytes"]}
    events = []
    digest, bootstrap = target.read_manifest_bootstrap(counter, events)
    manifest_path = Path(sys.argv[1])
    with manifest_path.open("rb", buffering=0) as stream:
        manifest_raw = stream.read(4097)
    if len(manifest_raw) > 4096:
        raise ValueError("COMPONENT_MANIFEST_WIDTH")
    manifest = json.loads(manifest_raw)
    calculated = _sha2.sha256(manifest_raw).hexdigest()
    identity = (manifest["pid"] == os.getpid() and manifest["created"] == created)
    matches = digest == calculated
    result = {"schema": "r56-postbirth-bootstrap-component/1",
              "state": "PASS_COMPONENT" if identity and matches else
                       "DIGEST_MISMATCH" if identity and not matches else "IDENTITY_MISMATCH",
              "pid": os.getpid(), "created": created, "digest": digest, "calculated": calculated,
              "bootstrap": bootstrap, "bootstrap_events": events, "counter": counter,
              "loader_charge": charge, "formal_main_called": False}
    wire = (json.dumps(result, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
    if len(wire) > 8192:
        raise ValueError("COMPONENT_REPORT_WIDTH")
    sys.stdout.buffer.write(wire)
    sys.stdout.buffer.flush()
    return 0 if identity and matches else 7


if __name__ == "__main__":
    raise SystemExit(main())
