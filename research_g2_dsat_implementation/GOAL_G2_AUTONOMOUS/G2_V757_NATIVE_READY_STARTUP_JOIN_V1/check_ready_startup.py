"""Run the frozen READY and activation methods with bounded in-memory I/O."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
import time
from types import ModuleType, SimpleNamespace as Box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BRIDGE = Box(**runpy.run_path(str(HERE / "native_ready_startup.py")))
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
LANE_PREFIX = r"\\.\pipe\g2-native-authority-v670-"
BIRTH = dict(created=134411094075636605, exited=0, image=r"C:\fixture.exe", in_job=False)
PARENT, AUTHORITY, MANAGER = (dict(BIRTH, pid=pid) for pid in (200, 201, 202))
ENDPOINTS = {"control": LANE_PREFIX + "1" * 32, "observer": LANE_PREFIX + "2" * 32,
             "witness": r"\\.\pipe\g2-native-commit-v684-" + "3" * 32}
ACL = {name: {"descriptor_sha256": "a" * 64, "ordinary_maximum": 0} for name in ENDPOINTS}
PLAN = CODE / ("g2_native_manager_plan_" + "4" * 32 + ".json")
BODY = b'{"fixture":true}'
REFERENCE = {"path": str(PLAN), "identity": "5" * 48, "bytes": len(BODY), "sha256": sha256(BODY).hexdigest()}
PARENT_REF = {"path": str(CODE), "identity": "6" * 48, "descriptor_sha256": "7" * 64,
              "owner": "S-1-5-32-544", "ordinary_maximum": 0}


def load(ref):
    path = Path(ref["path"])
    raw = path.read_bytes()
    assert ("bytes" not in ref or len(raw) == ref["bytes"]) and sha256(raw).hexdigest() == ref["sha256"]
    module = ModuleType("_frozen_ready_" + ref["sha256"][:16])
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


class File:
    closed = False

    def __init__(self):
        self.offset = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.closed = True


class Wire:
    def __init__(self, *, refuse=False):
        self.pending = bytearray()
        self.writes = []
        self.before_read = None
        self.refuse = refuse

    def write(self, packet):
        if self.refuse:
            raise ValueError("V757_FIXTURE_READY_WRITE_REFUSED")
        self.writes.append(len(packet))
        self.pending.extend(packet)

    def read_exact(self, count, deadline):
        if len(self.pending) < count and self.before_read is not None:
            callback, self.before_read = self.before_read, None
            callback()
        if len(self.pending) < count:
            raise ValueError("V757_FIXTURE_FRAME_MISSING")
        end = bytes(self.pending[:count])
        del self.pending[:count]
        return end


def lane(transport, sdk, api, reg, wire, peer, actor, *, server):
    item = transport.StartupPeerLane.__new__(transport.StartupPeerLane)
    item.sdk, item.api, item.registration, item.pipe = sdk, api, reg, wire
    item.peer, item.peer_birth = peer, peer.birth
    steps = transport.PARENT_STEPS[actor]
    item.steps = steps if server else tuple(("receive" if op == "send" else "send", phase) for op, phase in steps)
    item.index, item.uncertain, item.maximum_polls = 0, False, 8
    item.read_exact = wire.read_exact
    item.verify_link = lambda: reg.verify_original(api, peer, item.peer_birth)
    return item


def case(modules, mode):
    transport, base_reg, cycle, session, staged, receiver, entry, sdk_source = modules
    authority_events, manager_calls = [], []
    deadline = time.monotonic_ns() + 3_000_000_000
    parent, auth, manager = (Box(birth=birth, closed=False, value=birth["pid"])
                             for birth in (PARENT, AUTHORITY, MANAGER))
    ordinary = Box(closed=False)

    def verify_original(api, original, birth):
        assert not original.closed and birth == original.birth
        return original.birth

    reg = Box(live_shape=base_reg.live_shape, valid_endpoint=base_reg.valid_endpoint,
              valid_witness_endpoint=base_reg.valid_witness_endpoint, verify_original=verify_original,
              AuthorityRegistrationClient=lambda channel: Box(register_issuer=lambda: None))

    def sdk(birth):
        return Box(moment_ns=time.monotonic_ns, bounded_canonical=sdk_source.bounded_canonical,
                   verified_admin=lambda api, job_free: {"process": birth}, OWNER_SID="fixture",
                   MAX_RECORD=sdk_source.MAX_RECORD)

    def api():
        api_budget = Box(work_until_ns=deadline, tail_until_ns=deadline + 1, cleanup=False)
        return Box(budget=api_budget, write=lambda pipe, packet: pipe.write(packet), wait=lambda original, n: False,
                   token=lambda original: {"user_sid": "fixture", "type": 1, "elevated": 1, "appcontainer": False},
                   linked_ordinary_token=File, open=lambda *args, **kwargs: File(),
                   identity=lambda original, path, **kwargs: PARENT_REF if path == CODE else REFERENCE,
                   descriptor=lambda original: {"owner": PARENT_REF["owner"], "protected": True,
                                                "sha256": PARENT_REF["descriptor_sha256"], "raw": b"fixture"},
                   allowed_mask=lambda *args: 0, source_end_identity=lambda *args: None)

    class PreparedSession(session.QualifiedAuthoritySession):
        def listen_on(self, name, inspect):
            role = next(role for role, endpoint in ENDPOINTS.items() if endpoint == name)
            return self.held.enter_context(File()), ACL[role]

        def serve_once(self):
            authority_events.append("ready_callback_accepted")
            raise ValueError("V757_FIXTURE_STOP_BEFORE_REGISTRATION")

    with ExitStack() as held:
        authority_api, parent_api, manager_api = (api() for _ in range(3))
        authority_sdk, parent_sdk, manager_sdk = map(sdk, (AUTHORITY, PARENT, MANAGER))
        ready_wire = Wire(refuse=mode == "first_ready_write_failure")
        ready_send = lane(transport, authority_sdk, authority_api, reg, ready_wire, parent, "authority", server=False)
        expect_auth = dict(AUTHORITY, created=AUTHORITY["created"] + 1) if mode == "wrong_authority_birth" else AUTHORITY
        start_ready = BRIDGE.authority_ready_callback(
            ready_send, manager_birth=MANAGER, authority_birth=expect_auth, endpoints=ENDPOINTS, deadline=deadline)
        fields = {"manager_original": manager, "manager_birth": MANAGER, "endpoints": ENDPOINTS,
                  "images": dict.fromkeys(("observer", "issuer", "entry"), "fixture.exe"),
                  "directory_reference": {"path": str(CODE)}, "offer": lambda *args: None,
                  "deadlines": {name: deadline - gap for name, gap in
                                (("registration", 20), ("commit", 10), ("approval", 0))},
                  "limits": {"frame_request": 2048, "frame_response": 2048, "read_polls": 8,
                             "connect_polls": 8, "interval_ns": 1}}
        constructors = {"AuthoritySession": Box(QualifiedAuthoritySession=PreparedSession),
                        "AuthorityRegistration": reg,
                        "AuthorityListenerDescriptor": Box(listener_descriptor_reader=lambda *args: None)}
        constructors.update(dict.fromkeys(("AuthorityReferenceChannel", "CommitWitness",
                                           "AuthorityReferenceServer", "AuthorityDocumentRecords")))
        pins = Box(sdk=authority_sdk, api=authority_api, held=held, load_once=lambda: constructors)
        authority_cycle = cycle.NativeAuthorityCycle(
            pins, fields, ready=start_ready, independent_decision=lambda *args: None,
            manager_reference=lambda *args: None, lane_limits={}, tail_deadline_ns=deadline + 1)
        cycle_result = authority_cycle.run_once()
        result = {"mode": mode, "authority_result": cycle_result, "ready_frame_bytes": ready_wire.writes,
                  "authority_reached_fixture_boundary": bool(authority_events), "plan_publications": 0,
                  "manager_entries": 0}
        if mode in ("wrong_authority_birth", "first_ready_write_failure"):
            expected = {"wrong_authority_birth": "NATIVE_STARTUP_READY_AUTHORITY_ORIGINAL",
                        "first_ready_write_failure": "V757_FIXTURE_READY_WRITE_REFUSED"}[mode]
            assert cycle_result["stage"] == "ready_confirmation" and cycle_result["issue"] == expected
            assert not authority_events and not ready_wire.writes and ready_send.index == 0
            return result

        assert authority_events == ["ready_callback_accepted"] and len(ready_wire.writes) == 1
        assert cycle_result["issue"] == "V757_FIXTURE_STOP_BEFORE_REGISTRATION"
        to_manager, to_parent = Wire(), Wire()
        read_ready = lane(transport, parent_sdk, parent_api, reg, ready_wire, auth, "authority", server=True)
        peer = Box(**vars(manager)) if mode == "wrong_manager_original" else manager
        send_activation = lane(transport, parent_sdk, parent_api, reg, to_manager, peer, "manager", server=True)
        send_activation.read_exact = to_parent.read_exact
        manager_lane = lane(transport, manager_sdk, manager_api, reg, to_parent, parent, "manager", server=False)
        manager_lane.read_exact = to_manager.read_exact
        control_channel = Box(sequence=0, phase="first")

        def enter_manager(*args):
            assert to_parent.writes and receiver_object.plan_original is not None
            assert not receiver_object.plan_original.closed
            manager_calls.append("entered_under_plan_lease")
            control_channel.sequence, control_channel.phase = 2, None
            return 0

        endpoint = Box(connect=lambda *args: "fixture_control")
        receiver_object = receiver.ManagerActivationReceiver(
            manager_sdk, manager_api, held, lane=manager_lane, manager_birth=MANAGER,
            launcher_birth=PARENT, authority_original=auth, authority_birth=AUTHORITY,
            registration=reg, control_name=ENDPOINTS["control"], parent_reference=PARENT_REF,
            ordinary_token=ordinary, expected_plan=PLAN, entry_module=entry,
            endpoint_module=Box(ObserverAuthorityEndpoint=lambda *args: endpoint),
            channel_module=Box(AuthorityReferenceChannel=lambda *args, **kw: control_channel),
            manager_module=Box(run_positive_manager=enter_manager),
            channel_limits={"maximum_request": 2048, "maximum_response": 2048,
                            "maximum_polls": 8, "interval_ns": 1})
        manager_results = []
        to_parent.before_read = lambda: manager_results.append(receiver_object.run_once(deadline))

        def read_body(original, count):
            piece = BODY[original.offset:original.offset + count]
            original.offset += len(piece)
            return piece

        parent_api.read = read_body
        if mode == "manager_plan_identity_mismatch":
            manager_api.identity = lambda original, path, **kwargs: (
                PARENT_REF if path == CODE else {**REFERENCE, "identity": "0" * 48})
        sender = staged.StagedManagerActivation(
            parent_sdk, parent_api, reg, Box(bind_manager_plan=lambda *args: BODY),
            manager=manager, manager_birth=MANAGER, authority=auth, authority_birth=AUTHORITY,
            console=PARENT, ordinary=ordinary, endpoints=ENDPOINTS, plan_path=PLAN, deadline_ns=deadline)

        def publish_plan(path, body, stop):
            assert path == PLAN and body == BODY and stop == deadline
            result["plan_publications"] += 1
            return held.enter_context(File()), REFERENCE

        try:
            parent_result = BRIDGE.activate_over_startup_lanes(
                sender, authority_lane=read_ready, manager_lane=send_activation,
                approved_bytes=BODY, approved_sha256=REFERENCE["sha256"], publish_plan=publish_plan)
        except ValueError as error:
            assert mode == "wrong_manager_original" and str(error) == "NATIVE_STARTUP_ORIGINAL_LANES"
            assert not manager_results and result["plan_publications"] == 0 and not to_manager.writes
            return {**result, "outer_issue": str(error), "outer_ready_reads": read_ready.index}
        result.update(parent_result=parent_result, receiver_result=manager_results[0],
                      activation_frame_bytes=to_manager.writes, ack_frame_bytes=to_parent.writes,
                      manager_entries=len(manager_calls))
        assert result["plan_publications"] == 1 and not sender.plan_original.closed
        if mode == "normal":
            assert parent_result["state"] == "MANAGER_PLAN_ACKNOWLEDGED_ORIGINALS_HELD"
            assert manager_results[0]["state"] == "MANAGER_RETURNED_CONTROL_ORIGINALS_HELD"
            assert len(to_manager.writes) == len(to_parent.writes) == len(manager_calls) == 1
        else:
            assert manager_results[0]["issue"] == "MANAGER_ACTIVATION_PLAN_ORIGINAL_CHANGED"
            assert parent_result["state"] == "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY"
            assert not to_parent.writes and not manager_calls
    assert sender.plan_original.closed and receiver_object.plan_original.closed
    return result


def main():
    route_path = ROOT / "G2_V755_PUBLICATION_READBACK_AND_PHYSICAL_ROUTE_V1/native_current_route.actual.json"
    route = route_path.read_bytes()
    assert sha256(route).hexdigest() == "83a58ab04fdd138eba057ea51641c292cb2695012f5b5290daca3542b3db2578"
    current = json.loads(route)["selected"]
    receiver_key = ROOT / "G2_V756_NATIVE_MANAGER_ACTIVATION_RECEIVER_ACTUAL_V1.json"
    receiver_report = receiver_key.read_bytes()
    assert sha256(receiver_report).hexdigest() == "08ebe8b9cb55003b70a94521ffa9740cce5dfb00b23126b26bcb1aa733ffae01"
    receiver = load(json.loads(receiver_report)["candidate"])
    sdk_path = CODE / "cc02_windows_host_1a8397bec67994ad.py"
    sdk_source = load({"path": str(sdk_path),
                       "sha256": "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"})
    transport, reg, cycle, session, staged, entry = map(lambda name: load(current[name]),
        ("StartupPeerLane", "AuthorityRegistration", "AuthorityCycle", "AuthoritySession",
         "StagedManagerActivation", "ManagerAuthorityEntry"))
    prepared = {"authority_birth": AUTHORITY, "listener_acl": ACL}
    value = {**prepared, "manager_birth": MANAGER, "endpoints": ENDPOINTS}
    assert not transport.startup_value(reg, "ready", prepared)
    assert transport.startup_value(reg, "ready", value) and value is not True
    modules = (transport, reg, cycle, session, staged, receiver, entry, sdk_source)
    scenarios = ("normal", "wrong_authority_birth", "first_ready_write_failure",
                 "wrong_manager_original", "manager_plan_identity_mismatch")
    records = [case(modules, mode) for mode in scenarios]
    result = {"state": "PASS_FROZEN_READY_AND_ACTIVATION_COMPOSITION_CONTROLS",
              "scope": "Exact V729 preparation logic, V711 cycle, V734 frame processing, V733 activation, "
                       "V756 receiver and V728 entry. Process, filesystem and pipe effects are models.",
              "direct_prepared_shape_rejected": True, "raw_success_reply_is_not_cycle_true": True,
              "controls": records, "formal_native_starts": 0, "protected_writes": 0, "credential_reads": 0}
    with (HERE / "ready_startup.controls.actual.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print(result["state"])


if __name__ == "__main__":
    main()
