"""Exercise both pre-budget reads on ordinary, unapproved fixture files."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FIXTURE = HERE / "fixture"
SDK_INPUT = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
LOCAL_SDK = FIXTURE / "sdk_fixture.py"
LOCAL_PLAN = FIXTURE / "plan_fixture.json"
OLD_MANAGER = BASE / "G2_V891_NATIVE_V890_SEVEN_OBJECT_PUBLICATION_V1/management_host.positive_candidate_v891.py"
NEW_MANAGER = HERE / "management_host.unapproved_v927.py"
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
MANAGER_PINS = {
    OLD_MANAGER: "6119504b126e8f8e24542adabc111b1a704148a25af827356bc761a5c19d6bdf",
    NEW_MANAGER: "3e3a3cf476fab8995ae1308885a44690b3755aecc3d13fba9a5006511099fd2b",
}
TRANSPORT_OWNER = "manager_transport_fixture"
SDK_REQUEST = 187149
PLAN_REQUEST = 131073
BOTH_REQUESTS = SDK_REQUEST + PLAN_REQUEST


def read_pin(path, want):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == want, path
    return raw


def write_new(path, raw):
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)


def install_sdk(raw):
    module = ModuleType("_v927_controlling_fixture_sdk")
    module.__file__ = str(LOCAL_SDK)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(LOCAL_SDK), "exec", dont_inherit=True), module.__dict__)
    return module


def manager_code(path):
    source = read_pin(path, MANAGER_PINS[path])
    tree = ast.parse(source, str(path))
    substitutions = {"CODE": "_fixture_code", "SDK": "_fixture_sdk"}
    changed = set()
    for line in tree.body:
        if isinstance(line, ast.Assign) and len(line.targets) == 1 and isinstance(line.targets[0], ast.Name):
            name = line.targets[0].id
            if name in substitutions:
                line.value = ast.copy_location(ast.Name(substitutions[name], ast.Load()), line.value)
                changed.add(name)
    assert changed == set(substitutions)
    return compile(ast.fix_missing_locations(tree), str(path), "exec", dont_inherit=True)


def exercise(sdk, path, maximum, plan_digest, observe, *, named=True, cleanup=False):
    code = manager_code(path)
    limits = sdk.default_limits()
    limits["R2"]["owners"] = {TRANSPORT_OWNER: {"work_calls": 6, "work_read_bytes": maximum,
                                                 "write_bytes": 0}} if named else {}
    now = sdk.moment_ns()
    budget = sdk.Budget(limits, now + 5_000_000_000, now + 6_000_000_000, role=TRANSPORT_OWNER, cleanup=cleanup)
    authority = object()
    pipe = object()

    def registrar():
        raise AssertionError("fixture reached authority registration")

    registrar.channel = SimpleNamespace(authority=authority, pipe=pipe, sdk=sdk, api=SimpleNamespace(budget=budget))
    namespace = {"__name__":"_v927_manager_fixture", "__file__":str(path),
                 "_fixture_code":FIXTURE, "_fixture_sdk":LOCAL_SDK}
    cleanup_modules = ("_v577_management_sdk", "_v927_management_sdk")
    assert all(name not in sys.modules for name in cleanup_modules)
    observe["budget"] = budget
    observe["opens"] = []
    try:
        exec(code, namespace)
        import_opens = len(observe["opens"])
        try:
            namespace["run_positive_manager"](
                {"path":str(LOCAL_PLAN), "bytes":PLAN_REQUEST - 1, "identity":"a"*48, "sha256":plan_digest},
                authority, pipe, registrar, registrar,
            )
        except (ValueError, sdk.HostRefusal) as error:
            issue = str(error)
        else:
            raise AssertionError("unapproved fixture activated")
        assert namespace["plan"] is None and namespace["api"] is None
        assert budget.process_starts == budget.created_files == budget.created_directories == 0
        return {"issue":issue, "fixture_opens":observe["opens"], "fixture_opens_on_module_load":import_opens,
                "charged_calls":budget.calls, "charged_read_bytes":budget.read_requests, "charges":budget.events}
    finally:
        observe["budget"] = None
        for name in cleanup_modules:
            sys.modules.pop(name, None)


def main():
    sdk_raw = read_pin(SDK_INPUT, SDK_SHA)
    assert len(sdk_raw) + 1 == SDK_REQUEST
    floor_path = BASE / "G2_V926_NATIVE_MANAGER_PREFIX_TARIFF_V1/selected_prefix.unapproved.json"
    floor = json.loads(read_pin(floor_path, "a17c6fb0065bc2f643d17559d909c75b8bce72b046e2e1c4ff68db29f3b43ba2"))
    assert floor["before_manager_meter_bootstrap_formula"]["maximum_at_legal_width"] == BOTH_REQUESTS
    plan = b'{"dispatch_enabled":false}'.ljust(PLAN_REQUEST - 1, b" ")
    plan_sha = sha256(plan).hexdigest()
    FIXTURE.mkdir()
    write_new(LOCAL_SDK, sdk_raw)
    write_new(LOCAL_PLAN, plan)
    sdk = install_sdk(sdk_raw)

    watched = {os.path.normcase(str(LOCAL_SDK)): "SDK", os.path.normcase(str(LOCAL_PLAN)): "plan"}
    observe = {"budget": None}

    def audit(event, args):
        active = observe["budget"]
        if active is None or event != "open" or not isinstance(args[0], str):
            return
        label = watched.get(os.path.normcase(args[0]))
        if label is not None:
            observe["opens"].append({"file":label, "charged_calls_before_open":active.calls,
                                     "charged_read_bytes_before_open":active.read_requests})

    sys.addaudithook(audit)
    old = exercise(sdk, OLD_MANAGER, BOTH_REQUESTS - 1, plan_sha, observe)
    exact = exercise(sdk, NEW_MANAGER, BOTH_REQUESTS, plan_sha, observe)
    short = exercise(sdk, NEW_MANAGER, BOTH_REQUESTS - 1, plan_sha, observe)
    first_short = exercise(sdk, NEW_MANAGER, SDK_REQUEST - 1, plan_sha, observe)
    bad_digest = exercise(sdk, NEW_MANAGER, BOTH_REQUESTS, "0"*64, observe)
    unnamed = exercise(sdk, NEW_MANAGER, BOTH_REQUESTS, plan_sha, observe, named=False)
    cleanup = exercise(sdk, NEW_MANAGER, BOTH_REQUESTS, plan_sha, observe, cleanup=True)
    assert old["charged_read_bytes"] == 0 and old["fixture_opens_on_module_load"] == 1
    assert [r["file"] for r in old["fixture_opens"]] == ["SDK", "plan"]
    assert old["issue"] == exact["issue"] == "POSITIVE_MANAGER_APPROVED_PLAN_REQUIRED"
    assert exact["charged_read_bytes"] == BOTH_REQUESTS and exact["charged_calls"] == 6
    assert exact["fixture_opens"] == [
        {"file":"SDK", "charged_calls_before_open":3, "charged_read_bytes_before_open":SDK_REQUEST},
        {"file":"plan", "charged_calls_before_open":6, "charged_read_bytes_before_open":BOTH_REQUESTS},
    ]
    assert short["issue"] == first_short["issue"] == "CC02_WORK_READ_LIMIT"
    assert short["fixture_opens"] == exact["fixture_opens"][:1] and short["charged_read_bytes"] == SDK_REQUEST
    assert not first_short["fixture_opens"] and first_short["charged_read_bytes"] == 0
    assert bad_digest["issue"] == "MANAGEMENT_FROZEN_INPUT" and bad_digest["fixture_opens"] == exact["fixture_opens"]
    assert bad_digest["charged_read_bytes"] == BOTH_REQUESTS
    assert unnamed["issue"] == "POSITIVE_MANAGER_TRANSPORT_R2_OWNER_REQUIRED" and not unnamed["fixture_opens"]
    assert cleanup["issue"] == "POSITIVE_MANAGER_BOUND_DEADLINE_EXPIRED" and not cleanup["fixture_opens"]
    cases = {"V891_short_baseline":old,"V927_exact":exact,"V927_one_byte_short":short,"V927_SDK_one_byte_short":first_short,
             "V927_wrong_digest":bad_digest,"V927_missing_owner":unnamed,"V927_cleanup_clock":cleanup}
    assert all(item["fixture_opens_on_module_load"] == 0 for name,item in cases.items() if name != "V891_short_baseline")
    result = {"schema":"g2-v927-native-bootstrap-budget-controls/1","state":"BOOTSTRAP_READS_PRECHARGED_AND_APPROVAL_REFUSAL_RETAINED",
              "manager_sources":{str(path):value for path,value in MANAGER_PINS.items()}, "sdk_sha256":SDK_SHA,
              "ordinary_fixture_plan":{"path":str(LOCAL_PLAN),"sha256":plan_sha,"bytes":len(plan),"dispatch_enabled":False},
              "named_fixture_budget_owner":TRANSPORT_OWNER,"selected_maximum_request_bytes":BOTH_REQUESTS,
              "maximum_charged_calls":6,"cases":cases,"formal_native_starts":0,"protected_writes":0,
              "credential_reads":0,"formal_dispatch_allowed":False,"candidate_published":False}
    write_new(HERE / "bootstrap_admission.controls.actual.json", (json.dumps(result, indent=2, ensure_ascii=False)+"\n").encode())
    print(json.dumps({"state":result["state"],"cases":{k:v["issue"] for k,v in cases.items()}}))


if __name__ == "__main__":
    main()
