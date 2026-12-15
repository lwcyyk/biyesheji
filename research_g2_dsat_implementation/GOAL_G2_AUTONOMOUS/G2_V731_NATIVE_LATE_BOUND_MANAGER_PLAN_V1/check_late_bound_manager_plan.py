import ast
import copy
import json
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

root = Path.cwd()
folder = next(path for path in root.glob("G2_V731_*") if path.is_dir())
candidate = folder / "late_bound_manager_plan.py"
published = next(path for path in root.glob("G2_V730_*_V1") if path.is_dir())
readback_path = published / "independent_readback.actual.json"
catalogue_path = next(path for path in root.glob("G2_V717_*") if path.is_dir()) / "catalogue.binding.actual.json"
site_path = next(path for path in root.glob("G2_V715_*") if path.is_dir()) / "probe.actual.json"
sdk_path = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
manager_path = Path(r"D:\G2-CC02-FormalHostCode-V1\management_host.positive_candidate_v729.py")
registration_path = Path(r"D:\G2-CC02-FormalHostCode-V1\authority_witness_registration_v729.py")

def ref(path, raw=None):
    raw = path.read_bytes() if raw is None else raw
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}

def load(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest, path
    return raw

def definitions(path, raw, names, scope):
    tree = ast.parse(raw, filename=str(path))
    selected = [fn for fn in tree.body if isinstance(fn, ast.FunctionDef) and fn.name in names]
    assert {fn.name for fn in selected} == set(names)
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), scope)
    return scope

catalogue_raw = load(catalogue_path, "90d78a84ff3864a66f45c8834cf13c4c605dd60769e641a234fc2ee46dd30ccf")
site_raw = load(site_path, "b9a5b9fa64c087b7d1f6947805443ffa37a972571360af9ce98ffdca47aa02fc")
readback_raw = readback_path.read_bytes()
readback = json.loads(readback_raw)
assert readback["state"] == "PASS_INDEPENDENT_READBACK_CURRENT_MANAGER_HANDOFF_ONLY"
checked = {row["role"]: row for row in readback["objects"]}
manager_raw = load(manager_path, checked["PositiveManager"]["sha256"])
registration_raw = load(registration_path, checked["AuthorityRegistration"]["sha256"])
sdk_raw = load(sdk_path, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d")
candidate_raw = load(candidate, "836305f41a382840d8f3168d670d59a3a57aa77b52d501d175c41b7c03066ae2")
binder = {}
exec(compile(candidate_raw, str(candidate), "exec"), binder)
bind = binder["bind_manager_plan"]
class HostRefusal(ValueError):
    pass

shared = {"json": json, "HostRefusal": HostRefusal}
definitions(sdk_path, sdk_raw, {"need", "canonical", "bounded_canonical"}, shared)
canonical = shared["canonical"]
regscope = {
    "BIRTH_FIELDS": {"pid", "created", "exited", "image", "in_job"},
    "require": binder["require"],
}
definitions(registration_path, registration_raw,
            {"valid_endpoint", "valid_witness_endpoint", "live_shape", "verify_original"}, regscope)
registration = SimpleNamespace(**regscope)
sdk = SimpleNamespace(INTERPRETER=r"C:\Program Files\Python314\python.exe",
                      OWNER_SID="S-1-5-21-1-2-3-1001", bounded_canonical=shared["bounded_canonical"])
catalogue = json.loads(catalogue_raw)["catalogue"]
assert catalogue["dispatch_enabled"] is False
assert all(value is None for value in catalogue["formal_approved_resources"].values())
driver = catalogue["positive_bootstrap_originals"]["PositiveDriver"]
observer = next(row for row in catalogue["observer_source_records"] if row["role"] == "Observer")
origin = json.loads(site_raw)["origin"]["console"]
console = {"pid": origin["pid"], "created": str(origin["created"]), "image": origin["image"]}
base = {
    "scope": "native-formal-positive-v693", "dispatch_enabled": True,
    "non_executable_fixture": "V731_IN_MEMORY_GATE_CONTROL_ONLY",
    "formal_native_starts": 0, "formal_native_remaining": 1, "maximum_observer_starts": 1,
    "formal_approved_resources": {f"R{index}": {"model_only": True} for index in range(1, 9)},
    "admin_console": console, "driver": driver, "observer_source_records": [observer],
    "run_directory": str(root / "G2_NATIVE_FORMAL_ATTEMPT_000000"),
    "native_positive": {
        "schema": "g2-native-positive-observer-capsule/2", "observer_limits": {},
        "authority_birth": None, "authority_limits": {}, "terminal_timeout_ms": 1000,
        "authority_endpoint": None,
    },
    "manager_limits": {"R1": {"automatic_reruns": 0}, "R2": {"owners": {"manager": {"starts": 1}}}},
    "issuer_formal_contract": {
        "schema": "g2-live-issuer-control-contract/1", "state": "APPROVED", "commit_witness": None,
        "formal_resources_approved": True, "formal_P_creates_allowed": 1,
    },
}
base_raw = canonical(base)
base_sha = sha256(base_raw).hexdigest()
original = SimpleNamespace(value=42, closed=False)
first = {"pid": 56001, "created": origin["created"] + 1001, "exited": 0,
         "image": str(sdk.INTERPRETER), "in_job": False}
second = {**first, "created": first["created"] + 1}
prefix = r"\\.\pipe\g2-native-authority-v670-"
witness_prefix = r"\\.\pipe\g2-native-commit-v684-"
endpoints = {"control": prefix + "a" * 32, "observer": prefix + "b" * 32, "witness": witness_prefix + "c" * 32}
other_endpoints = {"control": prefix + "d" * 32, "observer": prefix + "e" * 32,
                   "witness": witness_prefix + "f" * 32}
owner_token = {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 1, "appcontainer": False}

class PeerModel:
    def __init__(self, actual, token):
        self.actual = actual
        self.primary = token
        self.budget = self
        self.trace = []
    def charge(self, operation, **kwargs):
        self.trace.append(operation)
    def GetProcessId(self, handle):
        assert handle == original.value
        return self.actual["pid"]
    def fingerprint(self, handle, *, expected_pid):
        assert handle is original and expected_pid == self.actual["pid"]
        self.trace.append("fingerprint")
        return self.actual.copy()
    def token(self, handle):
        assert handle is original
        self.trace.append("token")
        return self.primary.copy()

def run(raw=base_raw, digest=base_sha, actual=first, claimed=first, endpoint_set=endpoints,
        token=owner_token, handle=original, expected=console):
    peer = PeerModel(actual, token)
    return bind(sdk, peer, registration, raw, digest, handle, claimed, endpoint_set, expected), peer.trace

def rewrite(path, value):
    changed = copy.deepcopy(base)
    leaf = changed
    for name in path[:-1]:
        leaf = leaf[name]
    leaf[path[-1]] = value
    body = canonical(changed)
    return {"raw": body, "digest": sha256(body).hexdigest()}

def changed_paths(before, after, prefix=""):
    if isinstance(before, dict) and isinstance(after, dict):
        assert before.keys() == after.keys()
        result = set()
        for key in before:
            result |= changed_paths(before[key], after[key], prefix + "." + key if prefix else key)
        return result
    return {prefix} if before != after else set()

def configure_model(result):
    plan_path = manager_path.parent / "V731_NONEXISTENT_TEST_PLAN.json"
    assert not plan_path.exists()
    reads, budgets = [], []
    def model_read(path, n, digest):
        assert path == plan_path and len(result) == n and sha256(result).hexdigest() == digest
        reads.append("exact_plan_input")
        return result
    def model_budget(values, *, role):
        assert role == "manager" and values == base["manager_limits"]
        budgets.append(role)
        return values
    manager = {"Path": Path, "json": json, "require": binder["require"], "exact": model_read,
               "CODE": manager_path.parent, "BASE": root, "ROLE_RUN": base["scope"], "plan": None,
               "sdk": SimpleNamespace(Win32=lambda budget: budget, new_budget=model_budget)}
    definitions(manager_path, manager_raw,
                {"positive_hex", "valid_authority_endpoint", "require_bootstrap_source_path",
                 "validate_admin_console", "require_commit_witness_contract", "configure_positive_manager"}, manager)
    manager["configure_positive_manager"]({"path": str(plan_path), "bytes": len(result),
                                         "sha256": sha256(result).hexdigest(), "identity": "0" * 48})
    assert manager["plan"] == json.loads(result) and len(reads) == len(budgets) == 1

dynamic = {"native_positive.authority_birth", "native_positive.authority_endpoint", "issuer_formal_contract.commit_witness"}
success = []
fixed_outputs = []
for birth, pipes in ((first, endpoints), (second, other_endpoints)):
    wire, trace = run(actual=birth, claimed=birth, endpoint_set=pipes)
    plan = json.loads(wire)
    assert changed_paths(base, plan) == dynamic
    assert plan["native_positive"]["authority_birth"] == birth
    assert plan["native_positive"]["authority_endpoint"] == pipes["observer"]
    assert plan["issuer_formal_contract"]["commit_witness"] == {
        "authority_pid": birth["pid"], "authority_created": str(birth["created"]), "endpoint": pipes["witness"],
    }
    assert trace == ["registration_original_pid", "fingerprint", "token"]
    configure_model(wire)
    fixed_outputs.append(wire)
    success.append({"model": f"possible_birth_{len(success) + 1}", "wire_bytes": len(wire),
                    "original_queries": trace, "V729_configuration": "PASS_MODEL_ONLY"})
assert fixed_outputs[0] != fixed_outputs[1]

duplicate = b'{"scope":"duplicate",' + base_raw[1:]
large = rewrite(("padding",), "")
large = rewrite(("padding",), "x" * (binder["PLAN_CAP"] - len(large["raw"])))
assert len(large["raw"]) == binder["PLAN_CAP"]
cases = {
    "pinned_base_digest": ("LATE_PLAN_APPROVED_BASE_BYTES", {"digest": "f" * 64}),
    "duplicate_base_member": ("LATE_PLAN_DUPLICATE_MEMBER", {"raw": duplicate, "digest": sha256(duplicate).hexdigest()}),
    "unapproved_resource": ("LATE_PLAN_EXISTING_RESOURCES", rewrite(("formal_approved_resources", "R3"), None)),
    "unapproved_issuer_contract": ("LATE_PLAN_EXISTING_CONTRACT_SCOPE", rewrite(("issuer_formal_contract", "state"), "DRAFT")),
    "same_PID_stale_birth": ("REGISTRATION_ORIGINAL_BIRTH_MISMATCH", {"actual": second}),
    "closed_original": ("LATE_PLAN_AUTHORITY_BIRTH", {"handle": SimpleNamespace(value=42, closed=True)}),
    "wrong_principal": ("LATE_PLAN_AUTHORITY_PRIMARY_TOKEN", {"token": {**owner_token, "user_sid": "S-1-0-0"}}),
    "job_bound_authority": ("LATE_PLAN_AUTHORITY_BIRTH", {"claimed": {**first, "in_job": True}}),
    "malformed_endpoint": ("LATE_PLAN_ENDPOINT_SCOPE", {"endpoint_set": {**endpoints, "observer": prefix + "A" * 32}}),
    "aliased_endpoints": ("LATE_PLAN_ENDPOINT_SCOPE", {"endpoint_set": {**endpoints, "observer": endpoints["control"]}}),
    "prefilled_authority_birth": ("LATE_PLAN_DYNAMIC_CAPSULE_SLOTS", rewrite(("native_positive", "authority_birth"), first)),
    "prefilled_observer_endpoint": ("LATE_PLAN_DYNAMIC_CAPSULE_SLOTS", rewrite(("native_positive", "authority_endpoint"), endpoints["observer"])),
    "prefilled_commit_witness": ("LATE_PLAN_EXISTING_CONTRACT_SCOPE", rewrite(("issuer_formal_contract", "commit_witness"), {})),
    "output_capacity": ("CC02_COMPLETE_SERIALIZED_CAPACITY", large),
}
refusals = {}
for name, (issue, kwargs) in cases.items():
    try:
        run(**kwargs)
    except ValueError as error:
        assert str(error) == issue, (name, issue, str(error))
        refusals[name] = str(error)
    else:
        raise AssertionError(f"{name} unexpectedly passed")
assert canonical(base) == base_raw
record = {
    "schema": "g2-v731-native-late-bound-manager-plan/1",
    "state": "PASS_COMPONENT_MODEL_ONLY",
    "candidate": ref(candidate, candidate_raw),
    "inputs": {key: ref(path, raw) for key, path, raw in (
        ("V730_independent_readback", readback_path, readback_raw), ("V729_manager", manager_path, manager_raw),
        ("V729_registration", registration_path, registration_raw), ("SDK", sdk_path, sdk_raw),
        ("V717_catalogue", catalogue_path, catalogue_raw), ("V715_console", site_path, site_raw),
    )},
    "separation": {
        "input_family": "Two possible authority births with the same PID, distinct FILETIMEs and endpoint sets, under one invariant plan and one permitted outcome.",
        "baseline": "Exact-byte full-plan approval after live discovery, with the same independently verified process handle and START decision.",
        "metric": "Additional post-birth full-plan approval cycles, excluding the independent START decision.",
        "prediction": "One frozen complete byte string fits at most one future; both futures lead to one additional full-plan approval each under the baseline. Late binding uses zero additional full-plan approvals with the invariant scope preapproved.",
        "counterexample": "The same PID with a new FILETIME fails the stale-bound input even when its image is unchanged. Both fresh bindings pass independently under the same model invariant bytes.",
    },
    "controls": {"successful": success, "expected_refusals": refusals, "only_changed_fields": sorted(dynamic)},
    "resource_delta_conditional": {
        "named_selected_calls_success_max": 16,
        "named_selected_calls_base_without_optional_package_sid": 14,
        "token_and_process_metadata_read_requests_bytes": 2676,
        "extra_token_handles_peak": 1,
        "returned_canonical_bytes_cap": 131072,
        "failure_close": "One token CloseHandle moves to tail if token interrogation raised; original authority process handle stays with caller.",
        "scope": "Sum for first successful binding using the frozen SDK. Includes optional package SID conversion and release. Excludes outer custody, journal, full aggregate memory, and protected publication.",
    },
    "conditions": [
        "Non-executable control assembled in memory with model peer, plan reader and budget constructor.",
        "Frozen resource approvals and authority endpoints supplied by the real issuer are still required.",
        "Approved digest must originate from the independently bound decision; V731 only checks byte equality.",
        "Pipe peers, protected plan issuance/readback, runtime integration and independent post-Commit START are separate gates.",
    ],
    "live_formal_approved_resources": catalogue["formal_approved_resources"],
    "formal_native_starts": 0, "formal_native_remaining": 1,
    "formal_R56": "NOT_RUN", "formal_28_54": "NOT_RUN", "goal_complete": False,
}
print(json.dumps(record, ensure_ascii=False, indent=2))

