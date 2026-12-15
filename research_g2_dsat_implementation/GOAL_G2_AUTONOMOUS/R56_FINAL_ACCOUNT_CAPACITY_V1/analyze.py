"""Evaluate V12 final-account byte envelopes under stated finite conditions."""
import hashlib
import io
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
source = here.parent / "R56_JOINT_READ_ACCOUNT_V2"
build = json.loads((source / "build_actual.json").read_text(encoding="utf-8"))
modules = {}
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
    raw = (source / name).read_bytes()
    assert len(raw) == build["sources"][name]["bytes"] and hashlib.sha256(raw).hexdigest() == build["sources"][name]["sha256"]
    module = types.ModuleType("_r56_final_bound_" + Path(name).stem)
    module.__file__ = str(source / name)
    sys.modules[module.__name__] = module
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    modules[name] = module
root, host, leaf = modules["root_provider.py"], modules["trusted_h.py"], modules["targeted_validator.py"]
root.json = json
assert root.PYTHON == host.PYTHON == leaf.PYTHON

class Budget:
    def __init__(self, used):
        self.used = dict(used)
    def take(self, name, amount=1):
        self.used[name] += amount

def evaluate(role, used, exports, source_read=None, children=None):
    output, budget, calls, encoded = io.BytesIO(), Budget(used), [], []
    root.sys = types.SimpleNamespace(stdout=types.SimpleNamespace(buffer=output))
    resolution = {"local": "RELEASED", "remote": "ROOT_CONFIRMATION_PENDING" if exports else "NONE",
                  "remote_count": len(exports)}
    protection = types.SimpleNamespace(ledger=types.SimpleNamespace(live_handles=0, retained=[]),
                                      exports=exports, direct_local_resolution=resolution)
    original = root.canonical
    def capture(value):
        raw = original(value)
        encoded.append(raw)
        return raw
    root.canonical = capture
    def io_call(operation, action, *args):
        calls.append(operation)
        budget.take("io")
        return action(*args)
    try:
        result = root.final_account(role, budget, protection, io_call,
                                    source_read_requests=source_read, child_read_snapshots=children)
        assert output.getvalue() == encoded[0] and len(calls) == 2
        return {"state": "RETURNED", "bytes": len(encoded[0]), "raw": encoded[0], "joint": result}
    except RuntimeError as error:
        assert str(error) == "FINAL_ACCOUNT_CAP" and not calls and not output.getvalue()
        return {"state": "REFUSED_BEFORE_OUTPUT", "bytes": len(encoded[0]), "raw": encoded[0], "joint": None}
    finally:
        root.canonical = original

max32, max64, count_cap = (1 << 32) - 1, (1 << 64) - 1, 33554432
identity = {"pid": max32, "creation_ticks": max64, "image": root.PYTHON}
def exports(paths, image=None):
    actor = dict(identity)
    if image is not None:
        actor["image"] = image
    return [{"path": str(path), "identity": "f" * 48, "handle": max64 - 1 - index, "ROOT_identity": actor}
            for index, path in enumerate(paths)]

host_paths = (Path(host.HOST_OUTPUT).parent, Path(host.HOST_OUTPUT))
leaf_paths = (Path(leaf.OUTPUT).parent, Path(leaf.OUTPUT))
common = {"io": 9998, "read_bytes": count_cap, "win32": count_cap, "clocks": count_cap,
          "control": count_cap, "payload": 2097152, "directories": count_cap, "pipe_hint": count_cap}
host_used = dict(common, directories=2)
leaf_used = {"io": 9998, "win32": 4096, "payload": 2097152, "faults": 37,
             "callbacks": 66, "trace": 20480, "milestones": 1280, "directories": 22}
host_result = evaluate("H", host_used, exports(host_paths))
leaf_result = evaluate("L", leaf_used, exports(leaf_paths), source_read=count_cap)
partial_used = dict(common, read_bytes=10000000)
partial = evaluate("ROOT", partial_used, [], children={"H": 10000000, "L": 10000000, "W": 3554432})
over = evaluate("ROOT", common, [], children={"H": count_cap, "L": count_cap, "W": count_cap})
assert all(x["state"] == "RETURNED" for x in (host_result, leaf_result, partial, over))
assert partial["joint"]["state"] == "PARTIAL_WITH_EXTERNAL_UNKNOWN"
assert over["joint"]["state"] == "KNOWN_CHARGE_EXCEEDS_LIMIT"
for name, result in (("H", host_result), ("L", leaf_result), ("ROOT_PARTIAL", partial), ("ROOT_OVER", over)):
    with (here / (name + ".raw")).open("xb") as fp:
        fp.write(result["raw"])

image = root.PYTHON
anchor = Path(image).anchor
alias = anchor + (".\\" * 1000) + str(Path(image).relative_to(anchor))
assert Path(alias) == Path(image) and len(alias) < 32768
alias_result = evaluate("H", host_used, exports(host_paths, alias))
assert alias_result["state"] == "REFUSED_BEFORE_OUTPUT" and alias_result["bytes"] > 4096
with (here / "H_alias_rejected.raw").open("xb") as fp:
    fp.write(alias_result["raw"])

rows = {name: {"state": result["state"], "bytes": result["bytes"],
               "sha256": hashlib.sha256(result["raw"]).hexdigest()}
        for name, result in (("H", host_result), ("L", leaf_result), ("ROOT_PARTIAL", partial),
                             ("ROOT_OVER", over), ("H_ALIAS_REJECTED", alias_result))}
record = {"schema": "r56-v12-final-account-conditional-capacity/1", "state": "CONDITIONAL_ENVELOPES_AND_ALIAS_COUNTEREXAMPLE",
          "source_hashes": {name: build["sources"][name]["sha256"] for name in modules},
          "rows": rows, "account_cap": 4096,
          "conditions": {"image_exact_spelling": root.PYTHON, "two_exports_for_H_and_L": True,
              "export_paths": {"H": [str(x) for x in host_paths], "L": [str(x) for x in leaf_paths]},
              "identity_hex_chars": 48, "pid_unsigned_32": True, "creation_and_handle_unsigned_64": True,
              "host_and_root_other_counters_at_most": count_cap,
              "L_counters": leaf_used, "io_before_report_at_most": 9998,
              "success_counters_do_not_exceed_limits": True},
          "alias_counterexample": {"path_equal_under_Path": True, "alias_characters": len(alias),
                                   "query_image_can_return_alias": "UNKNOWN", "output_written": False},
          "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "synthetic conditional report envelopes; actual policy maxima, canonical image spelling, failure paths and physical output costs remain unproved"}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "sizes": {k: v["bytes"] for k,v in rows.items()}}, ensure_ascii=True))
