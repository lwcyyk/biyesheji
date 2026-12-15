"""Run the pinned independent START protocol over real local diagnostic pipes."""

from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import time
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
CONTROL = HERE / "REFERENCE_ONLY_DO_NOT_CREATE"
ROLE_SET = {"consumer", "provider"}
PYTHON = Path(r"C:\Program Files\Python314\python.exe")


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(row):
    path = Path(row["path"])
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(row["bytes"] + 1)
    need(len(raw) == row["bytes"] and sha256(raw).hexdigest() == row["sha256"], "V1109_EXACT_SOURCE")
    return raw


def fake_ref(leaf, size, tag):
    return {"path": str(CONTROL / leaf), "identity": tag * 48, "bytes": size, "sha256": tag * 64}


APPROVAL = fake_ref("independent_start_approval.json", 8192, "a")
LABELS = ("normal", "stale", "late")


def review_for(label):
    current = {"commit_sha256": "c" * 64, "post_commit_challenge": {"normal": "1", "stale": "2", "late": "3"}[label] * 64,
               "entry_resumes": 0}
    for i, role in enumerate(("issuer", "entry", "observer")):
        current[role + "_pid"] = 2**32 - 1 - i
        current[role + "_created"] = str(2**64 - 1)
    return current


class BoundedWire:
    def __init__(self, api, sdk, pipe, *, corrupt_response=False):
        self.api, self.sdk, self.pipe = api, sdk, pipe
        self.corrupt_response = corrupt_response
        self.writes, self.reads = [], []

    def __getattr__(self, key):
        return getattr(self.api, key)

    def write(self, pipe, data):
        need(pipe is self.pipe and 4 < len(data) <= 4096, "V1109_FRAME_WRITE_SCOPE")
        if self.corrupt_response:
            parsed = json.loads(data[4:])
            need(len(self.writes) == 0 and parsed["action"] == "independent_start_receipt", "V1109_STALE_FIXTURE_SCOPE")
            parsed["value"]["request_sha256"] = "0" * 64
            body = self.sdk.bounded_canonical(parsed, 4092)
            data = len(body).to_bytes(4, "little") + body
        self.writes.append({"requested": len(data), "sha256": sha256(data).hexdigest()})
        return self.api.write(pipe, data)

    def read(self, pipe, width):
        need(pipe is self.pipe and 0 < width <= 4096, "V1109_FRAME_READ_SCOPE")
        data = self.api.read(pipe, width)
        self.reads.append({"requested": width, "returned": len(data)})
        return data


def bound_channel(module, sdk, api, pipe, peer, birth, *, stale_response=False):
    wire = BoundedWire(api, sdk, pipe, corrupt_response=stale_response)
    channel = module.AuthorityReferenceChannel(sdk, wire, pipe, peer, birth,
              maximum_request=4096, maximum_response=4092, maximum_polls=512, interval_ns=10_000_000)
    return channel, wire


def provider(runtime, sdk, api, held, ordinary, modules, peer, birth, endpoints, deadline, origin):
    session_class = modules["AuthoritySession"].QualifiedAuthoritySession
    host = SimpleNamespace(api=api, sdk=sdk, held=held, ordinary=ordinary,
                           limits={"connect_polls": 512, "interval_ns": 10_000_000})
    inspect = modules["AuthorityListenerDescriptor"].listener_descriptor_reader(api, need)
    listeners = {label: session_class.listen_on(host, endpoints[label], inspect) for label in LABELS}
    runtime["emit"](api, "PROVIDER_LISTENING", descriptors={key: value[1] for key, value in listeners.items()})
    effects = {}
    for label in LABELS:
        pipe = listeners[label][0]
        before = api.budget.snapshot()
        session_class.await_connection(host, pipe, deadline)
        channel, wire = bound_channel(modules["AuthorityReferenceChannel"], sdk, api, pipe, peer, birth,
                                      stale_response=label == "stale")
        times = {}

        def decide(review, request_sha, stop):
            need(review == review_for(label) and len(request_sha) == 64 and not CONTROL.exists(),
                 "V1109_SYNTHETIC_DECISION_ONLY")
            times.update(request_sha256=request_sha, request_deadline_ns=str(stop), decide_entered_ns=str(sdk.moment_ns()))
            if label == "late":
                while sdk.moment_ns() < stop + 20_000_000:
                    time.sleep(0.004)
            times["decide_returned_ns"] = str(sdk.moment_ns())
            return {"decision": "APPROVE", "approval": APPROVAL}

        responder = modules["IndependentStartProtocol"].IndependentStartResponder(
            channel, CONTROL, origin, modules["ObserverAuthorityEndpoint"].verify_original_peer, decide)
        try:
            response = responder.serve_once(deadline)
        except ValueError as error:
            need(label == "late" and str(error) == "AUTHORITY_REFERENCE_DEADLINE"
                 and len(wire.writes) == 0 and responder.spent and "decide_returned_ns" in times,
                 "V1109_PROVIDER_UNEXPECTED_REFUSAL")
            state = str(error)
        else:
            need(label != "late" and response["state"] == "INDEPENDENT_DECISION_REPLY_SENT"
                 and response["request_sha256"] == times["request_sha256"] and len(wire.writes) == 1
                 and responder.spent, "V1109_PROVIDER_REPLY_SCOPE")
            state = response["state"]
        effects[label] = {"state": state, "times": times, "reads": wire.reads, "writes": wire.writes,
                          "meter": delta(before, api.budget.snapshot())}
    return effects


def consumer(sdk, api, held, modules, peer, birth, endpoints, deadline, origin):
    effects = {}
    for label in LABELS:
        before = api.budget.snapshot()
        connector = modules["ObserverAuthorityEndpoint"].ObserverAuthorityEndpoint(sdk, api, endpoints[label])
        pipe = connector.connect(held, peer, birth, deadline)
        channel, wire = bound_channel(modules["AuthorityReferenceChannel"], sdk, api, pipe, peer, birth)
        client = modules["IndependentStartProtocol"].IndependentStartReceipt(channel, CONTROL, origin["pid"])
        opened = sdk.moment_ns()
        cutoff = min(deadline, opened + (1_500_000_000 if label == "late" else 4_000_000_000))
        try:
            approval = client(review_for(label), cutoff)
        except ValueError as error:
            state = str(error)
            need(state == {"stale": "START_RECEIPT_REQUEST_MISMATCH", "late": "AUTHORITY_REFERENCE_DEADLINE"}.get(label)
                 and client.spent, "V1109_CONSUMER_UNEXPECTED_REFUSAL")
        else:
            need(label == "normal" and approval == APPROVAL and channel.sequence == 1 and client.spent,
                 "V1109_POSITIVE_REFERENCE_SCOPE")
            state = "ONE_SYNTHETIC_START_REFERENCE_BOUND"
        returned = sdk.moment_ns()
        try:
            client(review_for(label), cutoff)
        except ValueError as error:
            need(str(error) == "START_RECEIPT_ALREADY_SPENT", "V1109_RETRY_REFUSAL")
        else:
            raise ValueError("V1109_RETRY_ACCEPTED")
        need(len(wire.writes) == 1 and not CONTROL.exists(), "V1109_SINGLE_REQUEST_OR_FILE_SCOPE")
        effects[label] = {"state": state, "times": {"entered_ns": str(opened), "deadline_ns": str(cutoff),
                          "returned_ns": str(returned)}, "reads": wire.reads, "writes": wire.writes,
                          "meter": delta(before, api.budget.snapshot())}
    return effects


def delta(before, after):
    return {name: after[name] - before[name] for name in ("calls", "read_requests", "write_requests", "clock_reads")}


def main():
    need(len(sys.argv) == 5 and sys.argv[1] in ROLE_SET and Path(sys.executable) == PYTHON, "V1109_COMMAND_SCOPE")
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode, "V1109_RUNTIME_FLAGS")
    role = sys.argv[1]
    policy = json.loads(pinned({"path": str(HERE / "inputs.json"), "bytes": int(sys.argv[2]), "sha256": sys.argv[3]}))
    console = policy["console"]
    need(policy["role_source_sha256"] == sys.argv[4] and policy["formal_native_starts"] == 0
         and os.getppid() == console["pid"] and not CONTROL.exists(), "V1109_DIRECT_CONSOLE_PARENT_AND_SCOPE")
    helpers = policy["V873_helpers"]
    runtime = {"__name__": "_g2_v1109_v873_support", "__file__": helpers["path"]}
    exec(compile(pinned(helpers), helpers["path"], "exec", dont_inherit=True), runtime)
    sources = policy["protected_inputs"]
    sdk_record = sources["WindowsHostSDK"]
    sdk = runtime["compile_module"](Path(sdk_record["path"]), pinned(sdk_record), "sdk_v1109")
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=2048, work_read_bytes=2 * 1024 * 1024, tail_calls=256, tail_read_bytes=512 * 1024)
    limits["R1"]["process_starts"] = 0
    limits["R3"]["handles"] = 32
    api = sdk.Win32(sdk.new_budget(limits))
    origin = sdk.verified_admin(api, job_free=True)["process"]
    with ExitStack() as held:
        api.budget.charge("open_console_for_identity_only")
        parent = held.enter_context(sdk.OwnedHandle(api, api.OpenProcess(0x101000, False, console["pid"]), "parent_query_wait"))
        birth = api.fingerprint(parent, expected_pid=console["pid"])
        need(str(birth["created"]) == console["created"] and birth["image"] == console["image"]
             and not birth["exited"] and not birth["in_job"], "V1109_CONSOLE_ORIGINAL")
        ordinary = held.enter_context(api.linked_ordinary_token())
        names = ("AuthorityReferenceChannel", "ObserverAuthorityEndpoint", "AuthoritySession", "AuthorityListenerDescriptor", "IndependentStartProtocol")
        modules = {name: runtime["startup_source"](sdk, api, held, ordinary, name, sources[name]) for name in names}
        runtime["emit"](api, "DIRECT_ORIGINAL_BOUND", role=role, birth=origin, parent=os.getppid())
        config = runtime["receive"](api)
        need(set(config) == {"peer", "endpoints"}, "V1109_PIPE_CONFIG")
        peer, peer_birth = runtime["take_original"](sdk, api, held, config["peer"])
        endpoints = config["endpoints"]
        matcher = modules["ObserverAuthorityEndpoint"].LOCAL_ENDPOINT
        need(type(endpoints) is dict and set(endpoints) == set(LABELS)
             and len(set(endpoints.values())) == len(LABELS) and all(matcher.fullmatch(name) for name in endpoints.values()), "V1109_PIPE_NAMES")
        deadline = min(api.budget.work_until_ns, sdk.moment_ns() + 18_000_000_000)
        if role == "provider":
            effects = provider(runtime, sdk, api, held, ordinary, modules, peer, peer_birth, endpoints, deadline, origin)
        else:
            effects = consumer(sdk, api, held, modules, peer, peer_birth, endpoints, deadline, origin)
        runtime["emit"](api, "DIAGNOSTIC_EXCHANGE_COMPLETE", role=role, effects=effects, peer=peer_birth)
        need(runtime["receive"](api) == {"command": "release"} and not CONTROL.exists(), "V1109_RELEASE_OR_FILE_SCOPE")
    need(api.budget.live_handles == 0 and not api.budget.retained, "V1109_CLOSE")
    runtime["emit"](api, "ROLE_CLOSED", role=role, meter=api.budget.snapshot(), formal_native_starts=0)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, TypeError, KeyError) as error:
        print(json.dumps({"phase": "UNKNOWN_NO_RETRY", "issue": str(error)[:180]}), file=sys.stderr, flush=True)
        raise SystemExit(2)
