"""Cold interpreter controls for the derived guard and the creation status predicates."""
import ast
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import types

from command_admission import issuer_creation_observation
from record_and_bind import SDK_PATH, SDK_SHA, pinned


HERE = Path(__file__).resolve().parent
DRIVER = HERE / "observer_driver.source.v5.py"
SCOPE = {"formal_native_starts": 0, "issuer_starts": 0, "Entry_creates": 0, "private_observer_starts": 0}


def run_case(functions, manifest_rows, expected_error):
    code = """import sys
import _sha2
from pathlib import Path
import json
_code_open_events = []
_unknown_code_paths = []
_dynamic_compile = []
_code_suffixes = ('.py', '.pyc', '.pyd', '.dll', '.exe')
""" + functions + f"\nrows = {manifest_rows!r}\n"
    code += """_allowed_code = {normalized(row['path']) for row in rows}
sys.addaudithook(_source_event)
try:
    value = check_command_codec(rows, _code_open_events)
except RuntimeError as error:
    report = {'issue': str(error), 'code_opens': _code_open_events, 'unknown_code_paths': _unknown_code_paths}
else:
    report = {'issue': None, 'result': value, 'code_opens': _code_open_events, 'unknown_code_paths': _unknown_code_paths}
print(json.dumps(report), flush=True)
"""
    cold = subprocess.run([sys.executable, "-I", "-S", "-B", "-u", "-X", "utf8", "-c",
                           "import sys; data=sys.stdin.buffer.read(); exec(compile(data,'<command-codec-control>','exec'))"],
                          input=code.encode("utf-8"), capture_output=True, timeout=20, check=False)
    if cold.returncode or cold.stderr:
        raise RuntimeError(f"Cold interpreter returned {cold.returncode}: {cold.stderr[:1024]!r}")
    result = json.loads(cold.stdout)
    if result["issue"] != expected_error or result["unknown_code_paths"]:
        raise ValueError(f"Unexpected cold command gate result: {result}")
    if expected_error and result["code_opens"]:
        raise ValueError("Missing lease reached codec import")
    return result


def main():
    preparation = json.loads((HERE / "driver.preparation.json").read_bytes())
    driver_ref = preparation["driver"]
    source = pinned(DRIVER, driver_ref["bytes"], driver_ref["sha256"]).decode("utf-8")
    names = {"_source_event", "codec_paths", "normalized", "check_command_codec"}
    tree = ast.parse(source)
    chosen = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    if {node.name for node in chosen} != names:
        raise ValueError("Derived functions missing")
    functions = "\n\n".join(ast.get_source_segment(source, node) for node in chosen)
    fragment = json.loads((HERE / "source_manifest.fragment.json").read_bytes())
    rows = fragment["codec_additions"]
    sdk = types.ModuleType("_cold_command_readonly_leases")
    sdk.__file__ = str(SDK_PATH)
    sys.modules[sdk.__name__] = sdk
    exec(compile(pinned(SDK_PATH, 187148, SDK_SHA), str(SDK_PATH), "exec"), sdk.__dict__)
    api = sdk.Win32(sdk.new_budget())
    results = {}
    with ExitStack() as held:
        handles = []
        for row in rows:
            path = Path(row["path"])
            handle = held.enter_context(api.open(path, 0x80020080, share=1))
            identity = api.identity(handle, path)
            if identity["identity"] != row["identity"] or identity["bytes"] != row["bytes"]:
                raise ValueError("Cold fixture source object mismatch")
            raw = api.read(handle, row["bytes"])
            if len(raw) != row["bytes"] or sha256(raw).hexdigest() != row["sha256"] or api.read(handle, 1):
                raise ValueError("Cold fixture source content mismatch")
            handles.append((handle, identity))
        results["both_sources_held"] = run_case(functions, rows, None)
        results["legacy_manifest_missing_both"] = run_case(functions, [], "COMMAND_CODEC_SOURCE_LEASE_MISSING")
        results["missing_bytecode"] = run_case(functions, rows[:1], "COMMAND_CODEC_SOURCE_LEASE_MISSING")
        results["missing_source"] = run_case(functions, rows[1:], "COMMAND_CODEC_SOURCE_LEASE_MISSING")
        if not results["both_sources_held"]["code_opens"]:
            raise ValueError("Positive control did not observe a code open")
        for handle, identity in handles:
            api.source_end_identity(handle, identity)
    counters = api.budget.snapshot()
    if counters["live_handles"] or api.budget.retained or counters["process_starts"]:
        raise ValueError("Unexpected SDK process request or retained handle in cold controls")

    # Read the exact derived classifier from the driver, without importing its role entry point.
    classifier = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                      and node.name == issuer_creation_observation.__name__)
    scope = {}
    exec(compile(ast.Module(body=[classifier], type_ignores=[]), str(DRIVER), "exec"), scope)
    observe = scope[issuer_creation_observation.__name__]
    cases = {
        "intent_without_reservation": (True, 0, 0, False, False),
        "reservation_without_handle": (True, 0, 1, False, None),
        "returned_handle": (True, 0, 1, True, True),
        "unexpected_double_reservation": (True, 0, 2, True, None),
    }
    creation = {}
    for label, (intent, before, now, returned, expected) in cases.items():
        value = observe(intent, before, now, returned)
        if value["native_create_issued"] is not expected:
            raise ValueError(f"Wrong native creation inference: {label}")
        creation[label] = value

    report = {"schema": "g2-v583-cold-command-gate/1", "state": "PASS_COLD_PRECREATE_COMPONENT_ONLY",
              "driver": driver_ref, "physical_source_handles_held_across_cold_controls": len(rows),
              "fixture_python_starts": len(results), "cold_process_controls": results,
              "creation_boundary_controls": creation, "creation_boundary_evaluation": "SIMULATION_ONLY",
              "SDK_readonly_meter": counters, **SCOPE}
    path = HERE / "cold_command_gate.actual.json"
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({"state": report["state"], "codec_opens": results["both_sources_held"]["code_opens"],
                      "cold_controls": len(results), "boundary_controls": len(creation), **SCOPE}))


if __name__ == "__main__":
    main()
