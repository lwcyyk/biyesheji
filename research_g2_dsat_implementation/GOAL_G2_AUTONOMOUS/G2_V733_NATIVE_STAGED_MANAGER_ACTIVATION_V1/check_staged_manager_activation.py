"""Replay V733 handoff controls with the exact V731 binder and V729 registration."""

import contextlib
from copy import deepcopy
from hashlib import sha256
import io
from itertools import permutations
import json
from pathlib import Path
import runpy
from types import SimpleNamespace

root = Path.cwd()
here = Path(__file__).resolve().parent
prior = next(path for path in root.glob("G2_V731_*") if path.is_dir())
prior_test = prior / "check_late_bound_manager_plan.py"
with contextlib.redirect_stdout(io.StringIO()):
    prior_model = runpy.run_path(str(prior_test))
module = runpy.run_path(str(here / "staged_manager_activation.py"))
Gate = module["StagedManagerActivation"]
PlanPath = module["CODE"] / "V733_NONEXISTENT_MODEL_PLAN.json"
assert not PlanPath.exists()
sdk = SimpleNamespace(**vars(prior_model["sdk"]), moment_ns=lambda: 10)
registration = prior_model["registration"]
late_plan = SimpleNamespace(bind_manager_plan=prior_model["bind"])
console = prior_model["console"]
authority_birth = prior_model["first"]
manager_birth = {**authority_birth, "pid": 56000, "created": authority_birth["created"] - 1}
prepared = deepcopy(prior_model["base"])
prepared["model_padding"] = "x" * 24576
raw = prior_model["canonical"](prepared)
checksum = sha256(raw).hexdigest()
endpoint = prior_model["endpoints"]

new_birth = "manager_birth"
ready_event = "authority_ready"
bind_event = "plan_bound"
departure = "manager_activation"
def valid(order, edges):
    return all(order.index(a) < order.index(b) for a, b in edges)

edges = ((new_birth, ready_event), (ready_event, bind_event), (bind_event, departure))
all_orders = list(permutations((new_birth, ready_event, bind_event, departure)))
old = [order for order in all_orders if valid(order, edges + ((bind_event, new_birth),))]
new = [order for order in all_orders if valid(order, edges)]
assert old == [] and new == [(new_birth, ready_event, bind_event, departure)]

class Fixture:
    def __init__(self, fault=None):
        self.fault = fault
        self.manager = SimpleNamespace(value=42, closed=False, lane="manager")
        self.authority = SimpleNamespace(value=43, closed=False, lane="authority")
        self.plan = SimpleNamespace(value=44, closed=False)
        self.ordinary = SimpleNamespace(value=45, closed=False)
        self.births = {42: manager_birth, 43: authority_birth}
        self.terminated = set()
        self.budget = SimpleNamespace(work_until_ns=100)
        self.budget.charge = self.charge
        self.work = []
        self.events = []
        self.requests = []
        self.offset = 0
        self.identity_string = "a" * 48
        self.contents = b""
        self.releases = 0
        self.publications = 0

    def charge(self, operation, **kwargs):
        self.work.append(operation)

    def wait(self, handle, milliseconds):
        assert milliseconds == 0
        self.work.append("wait_" + handle.lane)
        return handle.value in self.terminated

    def GetProcessId(self, handle):
        return self.births[handle]["pid"]

    def fingerprint(self, handle, *, expected_pid):
        birth = self.births[handle.value].copy()
        assert birth["pid"] == expected_pid
        self.work.append("fingerprint_" + handle.lane)
        if self.fault == "stale" and handle is self.authority:
            birth["created"] += 1
        return birth

    def token(self, handle):
        assert handle is self.authority
        self.work.append("token_authority")
        return prior_model["owner_token"].copy()

    def read_ready(self, manager, authority, deadline):
        assert manager is self.manager and authority is self.authority and deadline == 99
        self.events.append("read_ready")
        acl = {key: {"descriptor_sha256": "d" * 64, "ordinary_maximum": 0} for key in endpoint}
        report = {"manager_birth": manager_birth.copy(), "authority_birth": authority_birth.copy(),
                  "endpoints": endpoint.copy(), "listener_acl": acl}
        if self.fault == "wrong_peer":
            report["authority_birth"]["pid"] += 1
        if self.fault == "malformed_birth":
            report["authority_birth"]["exited"] = False
        if self.fault == "unbounded_exception":
            class NonStringDetail:
                def __str__(self):
                    raise AssertionError("Do not format arbitrary failure arguments")
            raise ValueError(NonStringDetail())
        if self.fault == "ready_then_exit":
            self.terminated.add(self.authority.value)
        if self.fault == "listener_access":
            acl["observer"]["ordinary_maximum"] = 2
        return report

    def publish(self, path, bound, deadline):
        assert path == PlanPath and deadline == 99 and self.events == ["read_ready"]
        self.publications += 1
        self.events.append("publish")
        self.contents = bound
        loaded = json.loads(bound)
        assert loaded["native_positive"]["authority_birth"] == authority_birth
        if self.fault == "changed_bytes":
            self.contents = b"!" + bound[1:]
        if self.fault == "trailing_bytes":
            self.contents += b"!"
        if self.fault == "short_read":
            self.contents = b"!"
        if self.fault == "manager_exit_after_publish":
            self.terminated.add(self.manager.value)
        return self.plan, {"path": str(path), "identity": self.identity_string,
                           "bytes": len(bound), "sha256": sha256(bound).hexdigest()}

    def identity(self, handle, path, *, require_unique_link):
        assert handle is self.plan and path == PlanPath and require_unique_link
        self.work.append("identity")
        identity = self.identity_string if self.fault != "stale_file_id" else "b" * 48
        return {"identity": identity, "bytes": len(self.contents) if self.fault not in {"short_read", "trailing_bytes"}
                else len(self.normal_contents)}

    def descriptor(self, handle):
        assert handle is self.plan
        self.work.append("descriptor")
        return {"raw": b"modeled_descriptor", "owner": "S-1-5-32-544", "protected": True}

    def allowed_mask(self, descriptor, token):
        assert descriptor == b"modeled_descriptor" and token is self.ordinary
        self.work.append("ordinary_access")
        return 0x100 if self.fault == "write_access" else 0x1200A9

    def read(self, handle, maximum):
        assert handle is self.plan
        self.work.append("plan_read")
        self.requests.append(maximum)
        block = self.contents[self.offset:self.offset + maximum]
        self.offset += len(block)
        return block

    def source_end_identity(self, handle, before):
        assert handle is self.plan and before["identity"] == self.identity_string
        self.work.append("same_original_end")
        if self.fault == "changed_end":
            raise ValueError("MODEL_SOURCE_END_CHANGED")

    def send(self, manager, payload, deadline):
        assert manager is self.manager and deadline == 99
        assert payload["authority_birth"] == authority_birth and payload["control_endpoint"] == endpoint["control"]
        assert payload["plan"]["sha256"] == sha256(self.contents).hexdigest()
        self.events.append("send")
        self.releases += 1
        if self.fault == "no_ack":
            return None
        if self.fault == "malformed_ack":
            return {"manager_birth": {**manager_birth, "exited": False}, "plan_sha256": payload["plan"]["sha256"]}
        return {"manager_birth": manager_birth, "plan_sha256": payload["plan"]["sha256"]}

def acquire(case=None, normal_contents=None, approved=raw):
    f = Fixture(case)
    f.normal_contents = normal_contents
    g = Gate(sdk, f, registration, late_plan, manager=f.manager, manager_birth=manager_birth,
             authority=f.authority, authority_birth=authority_birth, console=console, ordinary=f.ordinary,
             endpoints=endpoint, plan_path=PlanPath, deadline_ns=99)
    actual = g.activate_once(approved, sha256(approved).hexdigest(), read_ready=f.read_ready,
                             publish_plan=f.publish, send_activation=f.send)
    return f, g, actual

f, gate, normal = acquire()
assert normal["state"] == "MANAGER_PLAN_ACKNOWLEDGED_ORIGINALS_HELD"
assert f.events == ["read_ready", "publish", "send"]
assert f.publications == f.releases == 1
assert len(f.requests) == 3 and f.requests[-1] == 1 and sum(f.requests) == len(f.contents) + 1
assert gate.plan_original is f.plan and all(not h.closed for h in (f.manager, f.authority, f.plan))
cap = prior_model["binder"]["PLAN_CAP"]
largest = {**prepared, "model_padding": prepared["model_padding"] + "x" * (cap - len(f.contents))}
largest_fixture, _, largest_result = acquire(approved=prior_model["canonical"](largest))
assert largest_result["state"] == normal["state"] and len(largest_fixture.contents) == cap
assert largest_fixture.requests == [module["READ_CHUNK"]] * 8 + [1]
cases = {
    "wrong_peer": ("authority_ready", "ACTIVATION_AUTHORITY_READY_BINDING", 0, 0),
    "malformed_birth": ("authority_ready", "ACTIVATION_AUTHORITY_READY_BINDING", 0, 0),
    "unbounded_exception": ("authority_ready", "ACTIVATION_COMPONENT_FAILURE", 0, 0),
    "listener_access": ("authority_ready", "ACTIVATION_AUTHORITY_LISTENER_ACCESS", 0, 0),
    "ready_then_exit": ("late_binding", "ACTIVATION_ORIGINAL_EXITED", 0, 0),
    "stale": ("late_binding", "REGISTRATION_ORIGINAL_BIRTH_MISMATCH", 0, 0),
    "stale_file_id": ("publication_readback", "ACTIVATION_PLAN_ORIGINAL_DIFFERENT", 1, 0),
    "changed_bytes": ("publication_readback", "ACTIVATION_PLAN_CONTENT_OR_EOF", 1, 0),
    "short_read": ("publication_readback", "ACTIVATION_PLAN_SHORT_READ", 1, 0),
    "trailing_bytes": ("publication_readback", "ACTIVATION_PLAN_CONTENT_OR_EOF", 1, 0),
    "changed_end": ("publication_readback", "MODEL_SOURCE_END_CHANGED", 1, 0),
    "write_access": ("publication_readback", "ACTIVATION_PLAN_PROTECTION", 1, 0),
    "manager_exit_after_publish": ("activation", "ACTIVATION_ORIGINAL_EXITED", 1, 0),
    "no_ack": ("activation", "ACTIVATION_ACK_UNKNOWN", 1, 1),
    "malformed_ack": ("activation", "ACTIVATION_ACK_UNKNOWN", 1, 1),
}
failure = {}
for name, expected in cases.items():
    fixture, tested, result = acquire(name, f.contents)
    assert result["state"] == "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY"
    assert (result["stage"], result["issue"], fixture.publications, fixture.releases) == expected
    assert result["activation_issued"] is bool(fixture.releases)
    assert all(not h.closed for h in (fixture.manager, fixture.authority, fixture.plan))
    if fixture.publications:
        assert tested.plan_original is fixture.plan
    try:
        tested.activate_once(raw, checksum, read_ready=fixture.read_ready, publish_plan=fixture.publish,
                             send_activation=fixture.send)
    except ValueError as e:
        assert str(e) == "ACTIVATION_ALREADY_SPENT"
    else:
        raise AssertionError("A consumed handoff accepted a second activation")
    assert (fixture.publications, fixture.releases) == expected[-2:]
    failure[name] = {**result, "publication_calls": fixture.publications, "release_calls": fixture.releases,
                     "read_requests": fixture.requests, "selected_model_operations": fixture.work,
                     "second_attempt": "REFUSED"}

record = {
    "scope": "In-memory normal and first-failure controls. No actual child, approved plan, publication or START.",
    "schedule_model": {"candidate_orders_examined": len(all_orders), "full_plan_before_creation_valid": len(old),
                       "staged_activation_valid": len(new), "only_valid_order": new[0]},
    "normal": {"state": normal["state"], "publication_calls": f.publications, "release_calls": f.releases,
               "plan_bytes": len(f.contents), "read_requests": f.requests, "selected_model_operations": f.work},
    "maximum_width": {"plan_bytes": cap, "read_requests": largest_fixture.requests,
                      "state": largest_result["state"]},
    "first_failures": failure,
}
print(json.dumps(record, ensure_ascii=False, indent=2))
