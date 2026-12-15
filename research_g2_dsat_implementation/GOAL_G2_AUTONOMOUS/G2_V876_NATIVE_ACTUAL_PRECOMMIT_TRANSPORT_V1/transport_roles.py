"""Use real peer pipes for synthetic pre-Commit reference frames only."""

from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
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
    need(len(raw) == row["bytes"] and sha256(raw).hexdigest() == row["sha256"], "V876_EXACT_SOURCE")
    return raw


def fake_ref(leaf, size, tag):
    return {"path": str(CONTROL / leaf), "identity": tag * 48, "bytes": size, "sha256": tag * 64}


MANIFEST = fake_ref("manifest.json", 32768, "a")
BIRTH = fake_ref("issuer_birth_receipt.json", 8192, "b")
PLAN = fake_ref("execution_plan.json", 32768, "c")
COMMIT = fake_ref("issuer_commit.json", 8192, "d")
REFERENCES = {"manifest.json": MANIFEST, "execution_plan.json": PLAN, "issuer_commit.json": COMMIT}
CTX = {key: value for i, role in enumerate(("issuer", "entry", "observer"))
       for key, value in ((role + "_pid", 2**32 - 1 - i), (role + "_created", str(2**64 - 1)))}


class BoundedWire:
    def __init__(self, api, sdk, pipe, *, corrupt_response=False):
        self.api, self.sdk, self.pipe = api, sdk, pipe
        self.corrupt_response = corrupt_response
        self.writes, self.reads = [], []

    def __getattr__(self, key):
        return getattr(self.api, key)

    def write(self, pipe, data):
        need(pipe is self.pipe and 4 < len(data) <= 4096, "V876_FRAME_WRITE_SCOPE")
        if self.corrupt_response:
            parsed = json.loads(data[4:])
            need(len(self.writes) == 0 and parsed["action"] == "offer_manifest", "V876_STALE_FIXTURE_SCOPE")
            parsed["value"]["request_sha256"] = "0" * 64
            body = self.sdk.bounded_canonical(parsed, 4092)
            data = len(body).to_bytes(4, "little") + body
        self.writes.append({"requested": len(data), "sha256": sha256(data).hexdigest()})
        return self.api.write(pipe, data)

    def read(self, pipe, width):
        need(pipe is self.pipe and 0 < width <= 4096, "V876_FRAME_READ_SCOPE")
        data = self.api.read(pipe, width)
        self.reads.append({"requested": width, "returned": len(data)})
        return data


def bound_channel(module, sdk, api, pipe, peer, birth, *, stale_response=False):
    wire = BoundedWire(api, sdk, pipe, corrupt_response=stale_response)
    channel = module.AuthorityReferenceChannel(sdk, wire, pipe, peer, birth,
              maximum_request=4096, maximum_response=4092, maximum_polls=512, interval_ns=10_000_000)
    return channel, wire


def provider(runtime, sdk, api, held, ordinary, modules, peer, birth, endpoints, deadline):
    session_class = modules["AuthoritySession"].QualifiedAuthoritySession
    host = SimpleNamespace(api=api, sdk=sdk, held=held, ordinary=ordinary,
                           limits={"connect_polls": 512, "interval_ns": 10_000_000})
    inspect = modules["AuthorityListenerDescriptor"].listener_descriptor_reader(api, need)
    listeners = {}
    for label, name in endpoints.items():
        listeners[label] = session_class.listen_on(host, name, inspect)
    runtime["emit"](api, "PROVIDER_LISTENING", descriptors={key: value[1] for key, value in listeners.items()})
    effects = {}
    for label in ("normal", "stale"):
        pipe = listeners[label][0]
        before = api.budget.snapshot()
        session_class.await_connection(host, pipe, deadline)
        channel, wire = bound_channel(modules["AuthorityReferenceChannel"], sdk, api, pipe, peer, birth,
                                      stale_response=label == "stale")
        supplied = []

        def verify():
            found = modules["ObserverAuthorityEndpoint"].verify_original_peer(api, pipe, peer, birth, server_end=True)
            need(found == birth, "V876_CLIENT_ORIGINAL")
            mode = wintypes.DWORD()
            api.budget.charge("diagnostic_server_byte_nowait", read=4)
            api.win(channel.pipe_state(pipe.value, ctypes.byref(mode), None, None, None, None, 0), "diagnostic pipe mode")
            need(mode.value & 3 == 1, "V876_SERVER_BYTE_NOWAIT")

        def lookup(leaf, context, stop):
            need(stop == deadline and {key: context[key] for key in CTX} == CTX and not CONTROL.exists(), "V876_TOY_REFERENCE_SCOPE")
            supplied.append(leaf)
            return REFERENCES[leaf]

        responder = modules["Candidate"].PrecommitReferenceResponder(channel, CONTROL, CTX,
                                                                      verify_peer=verify, lookup_issued=lookup)
        count = 3 if label == "normal" else 1
        for _ in range(count):
            responder.serve_next(deadline)
        need(responder.index == count and not responder.poisoned, "V876_RESPONSE_COUNT")
        effects[label] = {"roles": supplied, "reads": wire.reads, "writes": wire.writes,
                          "meter": delta(before, api.budget.snapshot())}
    return effects


def consumer(sdk, api, held, modules, peer, birth, endpoints, deadline):
    effects = {}
    for label in ("normal", "stale"):
        before = api.budget.snapshot()
        connector = modules["ObserverAuthorityEndpoint"].ObserverAuthorityEndpoint(sdk, api, endpoints[label])
        pipe = connector.connect(held, peer, birth, deadline)
        channel, wire = bound_channel(modules["AuthorityReferenceChannel"], sdk, api, pipe, peer, birth)
        offer = modules["Candidate"].PrecommitDocumentOffers(channel, CONTROL, CTX)
        if label == "normal":
            manifest = offer("manifest.json", CTX, deadline)
            need(manifest == MANIFEST, "V876_REPLY_MANIFEST")
            context = CTX | {"manifest": manifest, "issuer_birth_receipt": BIRTH}
            plan = offer("execution_plan.json", context, deadline)
            need(plan == PLAN and offer("issuer_commit.json", context | {"execution_plan": plan}, deadline) == COMMIT
                 and channel.sequence == 3 and channel.phase is None and not offer.poisoned, "V876_REPLY_COMMIT")
            state = "THREE_SYNTHETIC_REFERENCES_BOUND"
        else:
            try:
                offer("manifest.json", CTX, deadline)
            except ValueError as error:
                state = str(error)
                need(state == "PRECOMMIT_REPLY_REQUEST_MISMATCH" and offer.poisoned, "V876_STALE_WRONG_REFUSAL")
            else:
                raise ValueError("V876_STALE_ACCEPTED")
            try:
                offer("manifest.json", CTX, deadline)
            except ValueError as error:
                need(str(error) == "PRECOMMIT_SEQUENCE_SPENT", "V876_RETRY_SCOPE")
            else:
                raise ValueError("V876_STALE_RETRY_ACCEPTED")
        effects[label] = {"state": state, "reads": wire.reads, "writes": wire.writes,
                          "meter": delta(before, api.budget.snapshot())}
    return effects


def delta(before, after):
    return {name: after[name] - before[name] for name in ("calls", "read_requests", "write_requests", "clock_reads")}


def main():
    need(len(sys.argv) == 5 and sys.argv[1] in ROLE_SET and Path(sys.executable) == PYTHON, "V876_COMMAND_SCOPE")
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode, "V876_RUNTIME_FLAGS")
    role = sys.argv[1]
    policy = json.loads(pinned({"path": str(HERE / "inputs.json"), "bytes": int(sys.argv[2]), "sha256": sys.argv[3]}))
    console = policy["console"]
    need(policy["role_source_sha256"] == sys.argv[4] and policy["formal_native_starts"] == 0
         and os.getppid() == console["pid"] and not CONTROL.exists(), "V876_DIRECT_CONSOLE_PARENT_AND_SCOPE")
    helpers = policy["V873_helpers"]
    runtime = {"__name__": "_g2_v876_v873_support", "__file__": helpers["path"]}
    exec(compile(pinned(helpers), helpers["path"], "exec", dont_inherit=True), runtime)
    sources = policy["protected_inputs"]
    sdk_record = sources["WindowsHostSDK"]
    sdk = runtime["compile_module"](Path(sdk_record["path"]), pinned(sdk_record), "sdk_v876")
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=2048, work_read_bytes=2 * 1024 * 1024, tail_calls=256, tail_read_bytes=512 * 1024)
    limits["R3"]["handles"] = 32
    api = sdk.Win32(sdk.new_budget(limits))
    origin = sdk.verified_admin(api, job_free=True)["process"]
    with ExitStack() as held:
        api.budget.charge("open_console_for_identity_only")
        parent = held.enter_context(sdk.OwnedHandle(api, api.OpenProcess(0x101000, False, console["pid"]), "parent_query_wait"))
        birth = api.fingerprint(parent, expected_pid=console["pid"])
        need(str(birth["created"]) == console["created"] and birth["image"] == console["image"]
             and not birth["exited"] and not birth["in_job"], "V876_CONSOLE_ORIGINAL")
        ordinary = held.enter_context(api.linked_ordinary_token())
        names = ("AuthorityReferenceChannel", "ObserverAuthorityEndpoint", "AuthoritySession", "AuthorityListenerDescriptor")
        modules = {name: runtime["startup_source"](sdk, api, held, ordinary, name, sources[name]) for name in names}
        candidate = policy["local_candidate"]
        modules["Candidate"] = runtime["compile_module"](Path(candidate["path"]), pinned(candidate), "candidate_v876")
        runtime["emit"](api, "DIRECT_ORIGINAL_BOUND", role=role, birth=origin, parent=os.getppid())
        config = runtime["receive"](api)
        need(set(config) == {"peer", "endpoints"}, "V876_PIPE_CONFIG")
        peer, peer_birth = runtime["take_original"](sdk, api, held, config["peer"])
        endpoints = config["endpoints"]
        matcher = modules["ObserverAuthorityEndpoint"].LOCAL_ENDPOINT
        need(type(endpoints) is dict and set(endpoints) == {"normal", "stale"}
             and len(set(endpoints.values())) == 2 and all(matcher.fullmatch(name) for name in endpoints.values()), "V876_PIPE_NAMES")
        deadline = min(api.budget.work_until_ns, sdk.moment_ns() + 18_000_000_000)
        if role == "provider":
            effects = provider(runtime, sdk, api, held, ordinary, modules, peer, peer_birth, endpoints, deadline)
        else:
            effects = consumer(sdk, api, held, modules, peer, peer_birth, endpoints, deadline)
        runtime["emit"](api, "DIAGNOSTIC_EXCHANGE_COMPLETE", role=role, effects=effects, peer=peer_birth)
        need(runtime["receive"](api) == {"command": "release"} and not CONTROL.exists(), "V876_RELEASE_OR_FILE_SCOPE")
    need(api.budget.live_handles == 0 and not api.budget.retained, "V876_CLOSE")
    runtime["emit"](api, "ROLE_CLOSED", role=role, meter=api.budget.snapshot(), formal_native_starts=0)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, TypeError, KeyError) as error:
        print(json.dumps({"phase": "UNKNOWN_NO_RETRY", "issue": str(error)[:180]}), file=sys.stderr, flush=True)
        raise SystemExit(2)
