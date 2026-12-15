"""Exercise real Native READY and stop at the current unapproved plan."""

from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from types import ModuleType


HERE = Path(__file__).resolve().parent
SITE = HERE / "inputs.json"
PYTHON = Path(r"C:\Program Files\Python314\python.exe")
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
CAP = 8192
STAGES = {"manager", "authority", "coordinator"}


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def load_bytes(path, size, sha):
    with path.open("rb", buffering=0) as stream:
        data = stream.read(size + 1)
    need(len(data) == size and sha256(data).hexdigest() == sha, "V1084_BOOT_INPUT")
    return data


def compile_module(path, data, role):
    module = ModuleType("_g2_v1084_" + role)
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(data, str(path), "exec", dont_inherit=True), module.__dict__)
    return module


def emit(api, phase, **value):
    raw = json.dumps({"phase": phase, **value}, ensure_ascii=True, separators=(",", ":")).encode("ascii") + b"\n"
    need(len(raw) <= CAP, "V1084_STDOUT_CAP")
    api.budget.charge("diagnostic_stdio_write_and_flush", calls=2, write=len(raw))
    need(sys.stdout.buffer.write(raw) == len(raw), "V1084_STDOUT_SHORT")
    sys.stdout.buffer.flush()


def receive(api):
    api.budget.charge("diagnostic_stdin_read", read=CAP + 1)
    raw = sys.stdin.buffer.readline(CAP + 1)
    need(0 < len(raw) <= CAP and raw.endswith(b"\n"), "V1084_STDIN_BOUND_OR_EOF")
    value = json.loads(raw)
    need(type(value) is dict, "V1084_STDIN_OBJECT")
    return value


def pin_protected_source(api, held, ordinary, record, extension):
    path = Path(record["path"])
    need(path.parent == CODE and path.suffix == extension, "V1084_PROTECTED_SOURCE_PATH")
    original = held.enter_context(api.open(path, 0x80020080, share=1))
    facts = api.identity(original, path, require_unique_link=True)
    need(all(facts[k] == record[k] for k in ("identity", "bytes")), "V1084_PROTECTED_SOURCE_ID")
    desc = api.descriptor(original)
    maximum = api.allowed_mask(desc["raw"], ordinary)
    need(desc["protected"] and desc["owner"] == record["owner"] == "S-1-5-32-544"
         and desc["sha256"] == record["descriptor_sha256"] and maximum == record["ordinary_maximum"]
         and not maximum & 0xD0156, "V1084_PROTECTED_SOURCE_ACL")
    need(0 < facts["bytes"] <= 327680, "V1084_SOURCE_WIDTH")
    raw = api.read(original, facts["bytes"])
    need(len(raw) == facts["bytes"] and api.read(original, 1) == b""
         and sha256(raw).hexdigest() == record["sha256"], "V1084_SOURCE_EOF_SHA")
    api.source_end_identity(original, facts)
    return original, facts, raw


def startup_source(api, held, ordinary, role, record):
    _, _, raw = pin_protected_source(api, held, ordinary, record, ".py")
    return compile_module(Path(record["path"]), raw, role)


def manager_ready(api, held, ordinary, native_sources, origin):
    expected = {"S", "ROOT", "Entry", "issuer", "Observer", "PositiveDriver", "PositiveManager"}
    need(set(native_sources) == expected, "V1084_CURRENT_SOURCE_SET")
    originals = {}
    for name, row in native_sources.items():
        extension = ".exe" if name in {"S", "ROOT", "Entry", "issuer"} else ".py"
        original, facts, raw = pin_protected_source(api, held, ordinary, row, extension)
        if extension == ".py":
            compile(raw, row["path"], "exec", dont_inherit=True)
        originals[name] = (original, facts)
    identities = {name: facts["identity"] for name, (_, facts) in originals.items()}
    need(len(set(identities.values())) == len(expected), "V1084_SOURCE_ALIAS")
    emit(api, "DIRECT_ORIGINAL_BOUND", role="manager", birth=origin,
         parent=os.getppid(), source_originals=identities)
    need(receive(api) == {"command": "release"}, "V1084_MANAGER_RELEASE")
    for original, facts in originals.values():
        api.source_end_identity(original, facts)
    return identities


def take_original(sdk, api, held, claim):
    need(type(claim) is dict and set(claim) == {"handle", "pid", "created"}
         and type(claim["handle"]) is int and 0 < claim["handle"] < 2**64,
         "V1084_ORIGINAL_OFFER")
    original = held.enter_context(sdk.OwnedHandle(api, claim["handle"], "console_query_wait_copy"))
    birth = api.fingerprint(original, expected_pid=claim["pid"])
    need(birth["pid"] == claim["pid"] and str(birth["created"]) == claim["created"]
         and birth["exited"] == 0 and not birth["in_job"] and Path(birth["image"]) == PYTHON
         and not api.wait(original, 0), "V1084_OFFERED_ORIGINAL_LIVE")
    return original, birth


def forbidden(*_):
    raise ValueError("V1084_FORMAL_ACTION_REACHED")


def session(sdk, api, held, modules, manager, manager_birth, endpoints, deadline, native_sources):
    return modules["AuthoritySession"].QualifiedAuthoritySession(
        sdk=sdk, api=api, held=held, registration=modules["AuthorityRegistration"],
        channel=None, witness=None, references=None, records=None, manager_original=manager,
        manager_birth=manager_birth, endpoints=endpoints, images={"observer": str(PYTHON),
            "issuer": native_sources["issuer"]["path"], "entry": native_sources["Entry"]["path"]},
        directory_reference={"path": str(HERE / "CONTROL_DO_NOT_CREATE")},
        inspect_listener=modules["AuthorityListenerDescriptor"].listener_descriptor_reader,
        offer=forbidden, offer_start=forbidden,
        deadlines={"registration": deadline, "commit": deadline + 1, "approval": deadline + 2},
        limits={"frame_request": 2048, "frame_response": 2048, "read_polls": 256,
                "connect_polls": 512, "interval_ns": 10_000_000},
    )


def lane(sdk, api, modules, pipe, original, birth, *, server):
    return modules["StartupPeerLane"].StartupPeerLane(
        sdk, api, modules["AuthorityRegistration"], modules["ObserverAuthorityEndpoint"].verify_original_peer,
        pipe=pipe, peer=original, peer_birth=birth, actor="authority", server_end=server,
        maximum_polls=512, interval_ns=10_000_000,
    )


def readiness(sdk, api, held, role, ordinary, modules, origin, config, draft, console, native_sources):
    expected_peer = "coordinator" if role == "authority" else "authority"
    need(set(config) == {"manager", expected_peer, "startup", "endpoints"}, "V1084_CONFIG_SCOPE")
    manager, manager_birth = take_original(sdk, api, held, config["manager"])
    peer, peer_birth = take_original(sdk, api, held, config[expected_peer])
    need(len({manager_birth["pid"], peer_birth["pid"], origin["pid"]}) == 3, "V1084_DISTINCT_ACTORS")
    deadline = min(api.budget.work_until_ns - 4, sdk.moment_ns() + 18_000_000_000)
    endpoints = config["endpoints"]
    startup = config["startup"]
    registration = modules["AuthorityRegistration"]
    need(registration.valid_endpoint(startup) and startup not in endpoints.values(), "V1084_STARTUP_ENDPOINT_SCOPE")
    builder = session(sdk, api, held, modules, manager, manager_birth, endpoints, deadline, native_sources)
    if role == "authority":
        preparation = builder.prepare()
        connector = modules["ObserverAuthorityEndpoint"].ObserverAuthorityEndpoint(sdk, api, startup)
        client = connector.connect(held, peer, peer_birth, deadline)
        tx = lane(sdk, api, modules, client, peer, peer_birth, server=False)
        sender = modules["ReadyStartupJoin"].authority_ready_callback(tx, manager_birth=manager_birth,
                          authority_birth=origin, endpoints=endpoints, deadline=deadline)
        need(sender(preparation) is True and tx.index == 1, "V1084_ACTUAL_READY_NOT_SENT")
        emit(api, "AUTHORITY_READY_SENT", listener_acl=preparation["listener_acl"])
        need(receive(api) == {"command": "release"}, "V1084_AUTHORITY_RELEASE")
        return None

    builder.ordinary = ordinary
    inspect = builder.inspect_listener(api, need)
    listener, listener_acl = builder.listen_on(startup, inspect)
    emit(api, "STARTUP_LISTENING", acl=listener_acl)
    builder.await_connection(listener, deadline)
    rx = lane(sdk, api, modules, listener, peer, peer_birth, server=True)
    expected_plan = CODE / "g2_native_manager_plan_00000000000000000000000000000000.json"
    gate = modules["StagedManagerActivation"].StagedManagerActivation(
        sdk, api, registration, modules["LateManagerPlan"], manager=manager, manager_birth=manager_birth,
        authority=peer, authority_birth=peer_birth, console=console, ordinary=ordinary,
        endpoints=endpoints, plan_path=expected_plan, deadline_ns=deadline,
    )
    observed = {}

    def read_ready(expected_manager, expected_authority, stop):
        need(expected_manager is manager and expected_authority is peer, "V1084_READY_ORIGINALS")
        ready = rx.step("receive", "ready", stop)
        observed.update(ready)
        return ready

    refusal = gate.activate_once(draft, sha256(draft).hexdigest(), read_ready=read_ready,
                                 publish_plan=forbidden, send_activation=forbidden)
    need(rx.index == 1 and gate.plan_original is None and refusal == {
        "state": "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY", "stage": "late_binding",
        "issue": "LATE_PLAN_EXISTING_DISPATCH_SCOPE", "activation_issued": False}, "V1084_ACTUAL_READY_OR_PLAN_GATE")
    emit(api, "ACTUAL_READY_UNAPPROVED_PLAN_REFUSED", ready=observed, refusal=refusal)
    terminals = {}
    for name, original, birth in (("manager", manager, manager_birth), ("authority", peer, peer_birth)):
        need(api.wait(original, 8000), "V1084_ORIGINAL_WAIT_UNCONFIRMED")
        terminals[name] = {"terminal": api.terminal_fingerprint(original, birth), "exit": api.exit_code(original)}
        need(terminals[name]["exit"] == 0, "V1084_ORIGINAL_NONZERO")
    return terminals


def main():
    need(len(sys.argv) == 5 and sys.argv[1] in STAGES and Path(sys.executable) == PYTHON, "V1084_COMMAND_SCOPE")
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,
         "V1084_RUNTIME_FLAGS")
    role = sys.argv[1]
    site = json.loads(load_bytes(SITE, int(sys.argv[2]), sys.argv[3]))
    need(site["role_source_sha256"] == sys.argv[4] and site["formal_native_starts"] == 0, "V1084_FROZEN_ROLE_SOURCE")
    console = site["console"]
    need(os.getppid() == console["pid"], "V1084_DIRECT_CONSOLE_PARENT")
    roster = site['roles']
    native_sources = site['native_sources']
    need(roster['PositiveManager'] == native_sources['PositiveManager'], 'V1084_MANAGER_SOURCE_JOIN')
    sdk_file = roster["WindowsHostSDK"]
    sdk_path = Path(sdk_file["path"])
    sdk = compile_module(sdk_path, load_bytes(sdk_path, sdk_file["bytes"], sdk_file["sha256"]), "sdk")
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=1800, work_read_bytes=4 * 1024 * 1024, tail_calls=256, tail_read_bytes=512 * 1024)
    limits['R1']['process_starts'] = 0
    limits['R3']['handles'] = 32
    api = sdk.Win32(sdk.new_budget(limits))
    origin = sdk.verified_admin(api, job_free=True)["process"]
    terminal_sources = None
    with ExitStack() as held:
        api.budget.charge("query_original_admin_console")
        parent = held.enter_context(sdk.OwnedHandle(api, api.OpenProcess(0x101000, False, console["pid"]), "parent_query_wait"))
        parent_birth = api.fingerprint(parent, expected_pid=console["pid"])
        need(str(parent_birth["created"]) == console["created"] and parent_birth["image"] == console["image"]
             and not parent_birth["in_job"] and not parent_birth["exited"], "V1084_CONSOLE_BIRTH")
        ordinary = held.enter_context(api.linked_ordinary_token())
        if role == "manager":
            terminal_sources = manager_ready(api, held, ordinary, native_sources, origin)
            terminals = None
        else:
            needed = ("AuthoritySession", "AuthorityRegistration", "AuthorityListenerDescriptor", "StartupPeerLane",
                      "ObserverAuthorityEndpoint")
            needed += ("ReadyStartupJoin",) if role == "authority" else ("StagedManagerActivation", "LateManagerPlan")
            modules = {key: startup_source(api, held, ordinary, key, roster[key]) for key in needed}
            draft_pin = site["unapproved_base"]
            draft = load_bytes(Path(draft_pin["path"]), draft_pin["bytes"], draft_pin["sha256"])
            unapproved = json.loads(draft)
            need(unapproved["dispatch_enabled"] is False and not any(unapproved["formal_approved_resources"].values())
                 and unapproved["formal_native_starts"] == 0 and unapproved["formal_native_remaining"] == 1,
                 "V1084_UNAPPROVED_DRAFT_REQUIRED")
            emit(api, "DIRECT_ORIGINAL_BOUND", role=role, birth=origin, parent=os.getppid())
            terminals = readiness(sdk, api, held, role, ordinary, modules, origin, receive(api), draft, console, native_sources)
    need(api.budget.live_handles == 0 and not api.budget.retained, "V1084_ROLE_CLOSE_STATE")
    emit(api, "ROLE_CLOSED", role=role, terminals=terminals, terminal_sources=terminal_sources,
         final_meter=api.budget.snapshot(), formal_native_starts=0)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, TypeError, KeyError) as error:
        print(json.dumps({"phase": "UNKNOWN_NO_RETRY", "issue": str(error)[:180]}), file=sys.stderr, flush=True)
        raise SystemExit(2)
