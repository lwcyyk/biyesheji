"""Check the V869 source intake without executing the manager or observer."""

import ast
from contextlib import ExitStack, nullcontext
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
from types import ModuleType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRIOR_CHECK = ROOT / "G2_V867_NATIVE_V860_CURRENT_SOURCE_ROUTE_V1/readonly_route_check.py"
CANDIDATE = HERE / "management_host.positive_candidate_v869.py"


def source_namespace(body, path, harness, api, *, predecessor=False):
    tree = ast.parse(body)
    nodes = harness.selection(tree)
    extra_name = "exact" if predecessor else "SOURCE_READ_CHUNK"
    extra, = (node for node in tree.body
              if (isinstance(node, ast.FunctionDef) and node.name == extra_name)
              or (isinstance(node, ast.Assign)
                  and any(isinstance(target, ast.Name) and target.id == extra_name for target in node.targets)))
    directory = ROOT / "G2_NATIVE_FORMAL_ATTEMPT_000000"
    env = {"Path": Path, "os": os, "sha256": sha256, "ctypes": ctypes, "wintypes": wintypes,
           "DIRECTORY": directory, "api": api}
    exec(compile(ast.Module(body=[extra] + nodes, type_ignores=[]), str(path), "exec", dont_inherit=True), env)
    return env


class TracedRead:
    def __init__(self, path):
        self.path = path
        self.opens = 0
        self.requests = []

    def open(self, mode, *, buffering):
        self.opens += 1
        self.file = self.path.open(mode, buffering=buffering)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.file.close()

    def read(self, size):
        self.requests.append(size)
        return self.file.read(size)


def expect_refusal(callback, issue):
    try:
        callback()
    except ValueError as error:
        assert str(error) == issue, str(error)
        return str(error)
    raise AssertionError(issue + ": unexpectedly accepted")


def negative_checks(env, plan, observer):
    unsafe_reference = observer | {"identity": "0" * 48}
    result = {"mismatched_reference": expect_refusal(
        lambda: env["pin_runtime_sources"](None, None, plan, unsafe_reference),
        "MANAGEMENT_OBSERVER_RUNTIME_BINDING")}

    class ModelRead:
        def __init__(self, reference, data):
            self.reference = reference
            self.data = data
            self.reads = []
            self.opens = 0

        def open(self, *args, **kwargs):
            self.opens += 1
            return nullcontext(object())

        def identity(self, *args, **kwargs):
            return self.reference

        def read(self, _, size):
            self.reads.append(size)
            return self.data[:size] if len(self.reads) == 1 else b""

    for name, size, data, issue, requests in (
        ("over_one_chunk", 65537, b"", "MANAGEMENT_OBSERVER_BODY_WIDTH", []),
        ("short_body", 2, b"A", "MANAGEMENT_SOURCE_SHORT", [2]),
        ("wrong_digest", 2, b"AB", "MANAGEMENT_SOURCE_SHA", [2, 1]),
    ):
        ref = observer | {"bytes": size, "sha256": "0" * 64}
        api = env["api"] = ModelRead(ref, data)
        with ExitStack() as scope:
            result[name] = expect_refusal(lambda: env["pin_source"](scope, ref, keep_body=True), issue)
        assert api.opens == 1 and api.reads == requests
    return result


def main():
    predecessor_test = PRIOR_CHECK.read_bytes()
    assert len(predecessor_test) == 10348
    assert sha256(predecessor_test).hexdigest() == "3df30722b9ec6b76cc2b195176af9a9dc078fbfe8c1423f7e8c9c239fc942721"
    module = ModuleType("_v869_previous_readonly_support")
    module.__file__ = str(PRIOR_CHECK)
    exec(compile(predecessor_test, str(PRIOR_CHECK), "exec", dont_inherit=True), module.__dict__)
    _, v867 = module.accepted("V867")
    _, v868 = module.accepted("V868")
    assert sha256(predecessor_test).hexdigest() == v867["test_source"]["sha256"]
    route = json.loads(module.pinned(v867["unapproved_current_route"]))
    assert route["dispatch_enabled"] is False
    manager = route["native_route"]["source_roles"]["PositiveManager"]
    observer = route["catalogue"]["retained_observer"]
    plan = json.loads(module.pinned(v868["rebound_unapproved_base"]))
    assert plan["dispatch_enabled"] is False and plan["formal_native_remaining"] == 1
    assert all(value is None for value in plan["formal_approved_resources"].values())
    raw = CANDIDATE.read_bytes()
    assert len(raw) == 67959 and sha256(raw).hexdigest() == "b21491c2a90e8eb32cabbfb0c178d4dc9ca8989747ebbae6cc5b81fd3e5bb29d"
    compile(raw, str(CANDIDATE), "exec", dont_inherit=True)
    prior = module.pinned(manager)
    source = module.SDK_ENTRY.read_bytes()
    assert len(source) == 15435 and sha256(source).hexdigest() == module.SDK_ENTRY_SHA
    support = ModuleType("_g2_v869_readonly_sdk")
    support.__file__ = str(module.SDK_ENTRY)
    exec(compile(source, support.__file__, "exec", dont_inherit=True), support.__dict__)
    sdk, _ = support.sdk_api()
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=12000, work_read_bytes=64 * 1024 * 1024,
                        tail_calls=1024, tail_read_bytes=1024 * 1024)
    limits["R3"]["handles"] = 320
    api = sdk.Win32(sdk.new_budget(limits))
    new = source_namespace(raw, CANDIDATE, module, api)
    old = source_namespace(prior, manager["path"], module, api, predecessor=True)
    assert not new["DIRECTORY"].exists()

    with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
        before = api.budget.snapshot()
        sources, parents, descriptors, retained = new["pin_runtime_sources"](held, ordinary, plan, observer)
        actual_intake = module.meter_delta(before, api.budget.snapshot())
        assert actual_intake == v867["selected_actual"]["runtime_intake"]
        assert len(sources) == 167 and len(parents) == 27 and len(descriptors) == 8
        original, facts = next((handle, item) for handle, item in sources if item["identity"] == observer["identity"])
        assert not original.closed and len(retained) == facts["bytes"] == observer["bytes"] == 32071
        assert sha256(retained).hexdigest() == observer["sha256"]
        prior_path = TracedRead(Path(observer["path"]))
        previous_body = old["exact"](prior_path, observer["bytes"], observer["sha256"])
        assert retained == previous_body and prior_path.opens == 1 and prior_path.requests == [32072]
        del previous_body
        compile(retained, observer["path"], "exec", dont_inherit=True)
        del retained
        new["recheck_runtime_sources"](sources, parents, descriptors, ordinary)
    meter = api.budget.snapshot()
    assert meter["live_handles"] == meter["process_starts"] == meter["write_requests"] == 0 and not api.budget.retained
    assert not new["DIRECTORY"].exists()

    memory_env = source_namespace(raw, CANDIDATE, module, None)
    checks = negative_checks(memory_env, plan, observer)
    result = {"schema": "g2-v869-observer-original-body-reuse-readonly/1",
              "state": "PASS_SAME_ORIGINAL_BODY_AND_STATIC_COMPILATION", "actor": actor,
              "manager_sha256": sha256(raw).hexdigest(), "observer": observer, "runtime_intake": actual_intake,
              "old_independent_read": {"opens": prior_path.opens, "requests": prior_path.requests},
              "candidate_reload": {"opens": 0, "requests": []}, "saved_requested_bytes": 32072,
              "additional_retained_raw_body_bytes_current": observer["bytes"],
              "retained_raw_body_source_cap": new["SOURCE_READ_CHUNK"], "first_refusals": checks,
              "actual_selected_meter": meter, "formal_native_starts": 0, "new_G2_role_starts": 0,
              "protected_writes": 0, "credential_reads": 0}
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
