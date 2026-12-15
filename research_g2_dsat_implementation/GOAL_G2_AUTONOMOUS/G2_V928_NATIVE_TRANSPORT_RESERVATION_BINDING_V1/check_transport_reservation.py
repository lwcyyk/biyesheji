"""Check the transport reservation at the plan binder and on the bound manager side."""

import ast
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
SOURCE_PINS = {
    CODE / "cc02_windows_host_1a8397bec67994ad.py": "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d",
    CODE / "late_bound_manager_plan_v865.py": "d58edf57de52f9f05e9cd40e82b0edeb9b26fc4650e7a90d6a2001445865af77",
    HERE / "late_bound_manager_plan.unapproved_v928.py": "f2840d9fb6345ca258f7f21ac0f4e048bbcfc525105b6354903b4f68e3150356",
    HERE / "management_host.unapproved_v928.py": "9754141c5bf7117168e015a109e1e87f61d4b874039ac452855e4ab962d4e6d0",
    BASE / "G2_V892_NATIVE_PHYSICAL_ROSTER_REBIND_V1/UNAPPROVED_MANAGER_BASE_V891.json":
        "0a6881f480091b83c10dbc46b0528ddc75f5e8a6f3c8dd1862e7447fd2022b51",
}
OWNER = "manager_transport"
READ_METRICS = ("work_calls", "tail_calls", "work_read_bytes", "tail_read_bytes")


def source(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == SOURCE_PINS[path], path
    return raw


def module(path, label):
    value = ModuleType(label)
    value.__file__ = str(path)
    sys.modules[label] = value
    exec(compile(source(path), str(path), "exec", dont_inherit=True), value.__dict__)
    return value


def manager_functions():
    path = HERE / "management_host.unapproved_v928.py"
    tree = ast.parse(source(path))
    constants = {"MANAGER_TRANSPORT_OWNER", "TRANSPORT_OWNER_FIELDS"}
    functions = {"require", "manager_transport_budget", "require_manager_transport_reservation"}
    chosen = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in functions:
            chosen.append(node)
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id in constants for target in node.targets):
            chosen.append(node)
    assert len(chosen) == 5
    configure = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "configure_positive_manager")
    call_lines = {ast.unparse(node.func):node.lineno for node in ast.walk(configure) if isinstance(node, ast.Call)}
    assert (call_lines["require_manager_transport_reservation"] < call_lines["sdk.new_budget"] and
            call_lines["require_manager_transport_reservation"] < call_lines["sdk.Win32"])
    ns = {}
    exec(compile(ast.Module(body=chosen, type_ignores=[]), str(path), "exec", dont_inherit=True), ns)
    return SimpleNamespace(**{name:ns[name] for name in functions})


def expect(callback, label):
    try:
        callback()
    except ValueError as error:
        assert str(error) == label, (label, str(error))
        return label
    raise AssertionError(label)


def row(read, calls=8, starts=0):
    return {"instances":1, "work_calls":calls, "tail_calls":2, "work_read_bytes":read,
            "tail_read_bytes":32, "write_bytes":128, "starts":starts}


def calculate_joint(caps):
    owners = caps["R2"]["owners"]
    for field in READ_METRICS:
        caps["R2"][field] = sum(item["instances"] * item[field] for item in owners.values())
    caps["R6"]["write_bytes"] = sum(item["instances"] * item["write_bytes"] for item in owners.values())


def fixture_plan(sdk):
    caps = sdk.default_limits()
    caps["R2"]["owners"] = {"manager":row(50000, starts=1),"observer":row(50000, starts=1),OWNER:row(400000)}
    calculate_joint(caps)
    fields = {f"R{i}": {"fixture": True} for i in range(1, 9)}
    console = {"pid":101,"created":"1","image":"fixture-console"}
    return {"scope":"native-formal-positive-v693","dispatch_enabled":True,"formal_native_starts":0,"formal_native_remaining":1,
            "maximum_observer_starts":1,"formal_approved_resources":fields,"admin_console":console,"manager_limits":caps,
            "native_positive":{"schema":"g2-native-positive-observer-capsule/2","observer_limits":deepcopy(caps),
                               "authority_limits":{},"authority_birth":None,"authority_endpoint":None,"terminal_timeout_ms":50},
            "issuer_formal_contract":{"schema":"g2-live-issuer-control-contract/1","state":"APPROVED",
                                      "formal_resources_approved":True,"formal_P_creates_allowed":1,"commit_witness":None}}


def exercise_binder(sdk, baseline, binder):
    model = fixture_plan(sdk)
    console = model["admin_console"]
    birth = {"pid":102, "created":2, "exited":0, "image":str(sdk.INTERPRETER), "in_job":False}
    original = SimpleNamespace(closed=False)
    opens = []

    def observe(_api, received, expected):
        assert received is original and expected == birth
        opens.append("original_stub")
        return expected

    def token(received):
        assert received is original
        opens.append("token_stub")
        return {"user_sid":sdk.OWNER_SID,"type":1,"elevated":1,"appcontainer":False}

    registration = SimpleNamespace(valid_endpoint=lambda _:True, valid_witness_endpoint=lambda _:True,
                                   live_shape=lambda row:row == birth, verify_original=observe)
    api = SimpleNamespace(token=token)
    endpoints = {"control":"fixture-control","observer":"fixture-observer","witness":"fixture-witness"}

    def bind(module, plan):
        body = plan if type(plan) is bytes else json.dumps(plan,separators=(",",":")).encode()
        return module.bind_manager_plan(sdk,api,registration,body,sha256(body).hexdigest(),original,birth,endpoints,console)

    prototype = bind(binder, model)
    count = binder.MANAGER_BOOTSTRAP_FIXED_READ_REQUESTS + len(prototype)
    caps = model["manager_limits"]
    caps["R2"]["owners"][OWNER]["work_read_bytes"] = count
    caps["R2"]["owners"][OWNER]["work_calls"] = 6
    calculate_joint(caps)
    complete = bind(binder, model)
    assert len(complete) == len(prototype)
    assert json.loads(complete)["manager_limits"] == caps
    missing = deepcopy(model)
    missing["manager_limits"]["R2"]["owners"].pop(OWNER)
    calculate_joint(missing["manager_limits"])
    assert type(bind(baseline, missing)) is bytes
    opens.clear()
    errors = {"missing":expect(lambda:bind(binder,missing),"LATE_PLAN_MANAGER_TRANSPORT_OWNER_REQUIRED")}
    assert not opens
    short_joint = deepcopy(model)
    short_joint["manager_limits"]["R2"]["work_read_bytes"] -= 1
    errors["joint_read_one_byte_short"] = expect(lambda:bind(binder,short_joint),"LATE_PLAN_JOINT_TRANSPORT_RESERVATION")
    short_write = deepcopy(model)
    short_write["manager_limits"]["R6"]["write_bytes"] -= 1
    errors["joint_write_one_byte_short"] = expect(lambda:bind(binder,short_write),"LATE_PLAN_JOINT_TRANSPORT_RESERVATION")
    real = source(BASE / "G2_V892_NATIVE_PHYSICAL_ROSTER_REBIND_V1/UNAPPROVED_MANAGER_BASE_V891.json")
    errors["real_unapproved"] = expect(lambda:bind(binder,real),"LATE_PLAN_EXISTING_DISPATCH_SCOPE")
    assert not opens
    short_bootstrap = deepcopy(model)
    short_bootstrap["manager_limits"]["R2"]["owners"][OWNER]["work_read_bytes"] -= 1
    calculate_joint(short_bootstrap["manager_limits"])
    errors["bound_plan_one_byte_short"] = expect(lambda:bind(binder,short_bootstrap),"LATE_PLAN_MANAGER_BOOTSTRAP_RESERVATION")
    assert opens == ["original_stub","token_stub"]
    return caps, {"bound_fixture_bytes":len(complete),"selected_exact_transport_read_bytes":count,
                  "bound_document_persisted":False,"baseline_without_transport_row_accepted_model":True,"controls":errors}


def exercise_manager(sdk, manager, caps):
    authority, pipe = object(), object()
    registrar = SimpleNamespace()
    local = sdk.new_budget(deepcopy(caps), role=OWNER)
    registrar.channel = SimpleNamespace(authority=authority, pipe=pipe, sdk=sdk, api=SimpleNamespace(budget=local))
    assert manager.manager_transport_budget(authority, pipe, registrar) is local
    manager.require_manager_transport_reservation(caps, local)
    local.limits["R2"]["owners"][OWNER]["tail_read_bytes"] += 1
    excess = expect(lambda:manager.require_manager_transport_reservation(caps,local),
                    "POSITIVE_MANAGER_TRANSPORT_EXCEEDS_RESERVATION")
    existing = sdk.new_budget(deepcopy(caps), role="manager")
    registrar.channel.api.budget = existing
    alias = expect(lambda:manager.manager_transport_budget(authority,pipe,registrar),
                   "POSITIVE_MANAGER_TRANSPORT_R2_OWNER_REQUIRED")
    return {"exact_local_row":"PASS","local_one_byte_over":excess,"aliased_manager_role":alias}


def main():
    sdk = module(CODE / "cc02_windows_host_1a8397bec67994ad.py", "_v928_meter")
    baseline = module(CODE / "late_bound_manager_plan_v865.py", "_v928_prior_binder")
    binder = module(HERE / "late_bound_manager_plan.unapproved_v928.py", "_v928_binder")
    manager = manager_functions()
    alias_caps = sdk.default_limits()
    alias_caps["R2"]["owners"] = {"manager":row(318222)}
    calculate_joint(alias_caps)
    split = [sdk.new_budget(alias_caps,role="manager"), sdk.new_budget(alias_caps,role="manager")]
    for meter in split:
        meter.charge("controlled_alias_case", read=318222)
    assert sum(meter.read_requests for meter in split) == 636444
    caps, plan_results = exercise_binder(sdk, baseline, binder)
    result = {"schema":"g2-v928-native-transport-reservation-control/1",
              "state":"TRANSPORT_RESERVATION_JOINED_AT_PLAN_AND_MANAGER_FIXTURE_BOUNDARIES",
              "source_pins":{str(path):checksum for path,checksum in SOURCE_PINS.items()},
              "prior_double_meter_control":{"reserved_bytes":318222,"actual_SDK_meters_combined_charge":636444},
              "plan_binder":plan_results,"manager_channel":exercise_manager(sdk,manager,caps),
              "source_publication":False,"protected_writes":0,"formal_native_starts":0,
              "credential_reads":0,"formal_dispatch_allowed":False}
    with (HERE / "transport_reservation.controls.actual.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(json.dumps({key:result[key] for key in ("state","prior_double_meter_control","plan_binder","manager_channel")}))


if __name__ == "__main__":
    main()
