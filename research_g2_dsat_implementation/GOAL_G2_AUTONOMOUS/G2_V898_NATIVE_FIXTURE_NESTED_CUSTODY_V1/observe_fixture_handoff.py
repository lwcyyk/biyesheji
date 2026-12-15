"""Exercise the selected protected file-hand-off primitives on nonauthorizing fixture data."""

from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace as Box


HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "G2_NATIVE_FORMAL_ATTEMPT_999999"
ROOT_NAME = "G2_V898_NATIVE_FIXTURE_NESTED_CUSTODY_V1"
MODULES = ("AuthorizedDocumentHandoff", "PublishedOriginalLookup", "ContinuousProtectedPlan",
           "AuthorityRegistration", "AuthorityDocumentRecords")


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def digest(data):
    return sha256(data).hexdigest()


def exact(row):
    p = Path(row["path"])
    with p.open("rb", buffering=0) as f:
        data = f.read(row["bytes"] + 1)
    need(len(data) == row["bytes"] and digest(data) == row["sha256"], "V895_INPUT_BYTES")
    return data


def load_module(row, identifier):
    module = ModuleType("_g2_v895_" + identifier)
    module.__file__ = row["path"]
    sys.modules[module.__name__] = module
    exec(compile(exact(row), module.__file__, "exec", dont_inherit=True), module.__dict__)
    return module


def observed_rejection(action, expected):
    try:
        action()
    except ValueError as error:
        need(str(error) == expected, "V895_UNEXPECTED_REFUSAL")
        return expected
    raise ValueError("V895_MISSING_EXPECTED_REFUSAL")


def require_fixture_closure(before, after, retained):
    need(after["live_handles"] == before["live_handles"] and not retained,
         "V898_FIXTURE_SCOPE_CLOSE")
    need(after["created_files"] - before["created_files"] == 3,
         "V898_FIXTURE_CREATION_COUNT")


def read_fixture_chain(sdk, api, origin, cfg, modules):
    handoff = modules["AuthorizedDocumentHandoff"]
    unapproved = exact(cfg["actual_unapproved_base"])
    pre = api.budget.snapshot()
    actual_refusal = observed_rejection(lambda: handoff.approved_base(unapproved, digest(unapproved)),
                                       "PRECOMMIT_PUBLISH_FORMAL_SCOPE")
    need(api.budget.snapshot()["created_directories"] == pre["created_directories"]
         and api.budget.snapshot()["created_files"] == pre["created_files"] and not FIXTURE.exists(),
         "V895_UNAPPROVED_MUTATION")

    # The diagnostic can use only its own local fixture directory. The selected
    # production module is loaded unchanged; the fixture instance has a different base.
    need(HERE.name == ROOT_NAME and FIXTURE.parent == HERE and not FIXTURE.exists(), "V895_FIXTURE_NAMESPACE")
    handoff.BASE = HERE
    model_plan = sdk.canonical({"scope":"native-formal-positive-v693","dispatch_enabled":True,
        "formal_native_starts":0,"formal_native_remaining":1,"run_directory":str(FIXTURE),
        "formal_approved_resources":{key:{"fixture_only":True} for key in handoff.RESOURCE_KEYS},
        "issuer_formal_contract":{"state":"APPROVED","formal_resources_approved":True,"formal_P_creates_allowed":1},
        "fixture_only":True})
    model_digest = digest(model_plan)
    local_approval = object()
    scope = {role: {"pid": 2**32 - 12 - index, "created": 600 + index}
             for index, role in enumerate(("issuer", "entry", "observer"))}
    ctx = {key: value for role, row in scope.items() for key, value in (
        (role+"_pid",row["pid"]), (role+"_created",str(row["created"])))}
    need(origin["pid"] not in {row["pid"] for row in scope.values()}, "V895_DIAGNOSTIC_CONTEXT")
    leaves = tuple(leaf for leaf, _ in handoff.PRECOMMIT)
    payloads = {leaf: sdk.canonical({"schema":"g2-public-file-handoff-fixture/1","fixture_only":True,"leaf":leaf,
                                    "payload":"PUBLIC" * (1800 if index < 2 else 400)})
                for index,leaf in enumerate(leaves)}
    owner = modules["AuthorityRegistration"]
    meter_before = api.budget.snapshot()
    receipts = {}
    phases = []
    with ExitStack() as held:
        ordinary = held.enter_context(api.linked_ordinary_token())
        api.budget.charge("open_exact_fixture_publisher_for_query_wait")
        publisher_original = held.enter_context(sdk.OwnedHandle(api, api.OpenProcess(0x101000, False, origin["pid"]), "fixture-publisher-original"))
        api.create_directory(FIXTURE, "O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;RC;;;OW)")
        directory_original = held.enter_context(api.open(FIXTURE, 0x120081, directory=True, share=3))
        directory = api.identity(directory_original, FIXTURE, directory=True)
        desc = api.descriptor(directory_original)
        access = api.allowed_mask(desc["raw"], ordinary)
        need(desc["owner"] == "S-1-5-32-544" and desc["protected"] and not access & 0xD0156, "V895_FIXTURE_DIRECTORY_ACCESS")
        directory_ref = {"path":str(FIXTURE),"identity":directory["identity"],"descriptor_sha256":desc["sha256"],"ordinary_maximum":access}
        def verify_publisher():
            return owner.verify_original(api, publisher_original, origin) == origin

        def provide(leaf, request, _):
            body = payloads[leaf]
            binding = {"leaf":leaf,"request_sha256":request,"approved_base_sha256":model_digest,
                       "bytes":len(body),"sha256":digest(body)}
            return {"body":body,"decision":local_approval,"binding":binding}

        def approve_fixture(binding, decision, _):
            leaf = binding["leaf"]
            return (decision is local_approval and FIXTURE.parent == HERE and binding["approved_base_sha256"] == model_digest
                    and binding["sha256"] == digest(payloads[leaf]))

        publisher = handoff.AuthorizedDocumentHandoff(sdk, api, directory_original=directory_original,
            directory_reference=directory_ref, ordinary=ordinary, handoff_type=modules["ContinuousProtectedPlan"].FileWriteHandoff,
            verify_publisher=verify_publisher, verify_admitted_base=lambda raw,digest_:raw==model_plan and digest_==model_digest,
            verify_document_approval=approve_fixture, receive_authorized_body=provide, exact_plan=model_plan, exact_plan_digest=model_digest)
        def capture_lease(leaf, request, deadline):
            issued = publisher(leaf, request, deadline)
            held.enter_context(issued["lease"])
            return issued

        lookup = modules["PublishedOriginalLookup"].PublishedPrecommitLookup(sdk,api,owner,directory_original=directory_original,
                   directory_ref=directory_ref,ordinary=ordinary,publisher_original=publisher_original,publisher_birth=origin,
                   receive_publication=capture_lease)
        wall = min(api.budget.work_until_ns, sdk.moment_ns() + 25_000_000_000)
        intake_scope = Box(sdk=sdk, api=api, directory=FIXTURE, held=held, ordinary=ordinary, namespace_pins=[],pins=[],approval_until_ns=wall)
        docs = modules["AuthorityDocumentRecords"]
        intake = docs.ProtectedDocumentIntake(intake_scope,None,directory_ref)
        intake.pin_directory()
        for leaf, width in handoff.PRECOMMIT:
            start = api.budget.snapshot()
            reference = lookup(leaf,ctx,wall)
            confirmed, body = intake.read_file(reference,leaf,width,wall)
            need(confirmed==reference and body["fixture_only"] is True and body["schema"]=="g2-public-file-handoff-fixture/1",
                 "V895_SYNTHETIC_RECEIVER_SCOPE")
            if leaf=="manifest.json":
                fixture_scope = Box(directory=FIXTURE,entry_birth=scope["entry"],issuer_birth=scope["issuer"])
                receipts["formal_check_of_test_body"] = observed_rejection(lambda:docs.check_manifest(body,fixture_scope),"POSITIVE_MANIFEST_INSTANCE")
            writer = publisher.handoffs[-1]
            receiver = intake_scope.pins[-1][0]
            need(writer.writer.closed and writer.bridge.closed and writer.lease is not receiver
                 and not writer.lease.closed and not receiver.closed,"V895_CONTINUOUS_DISTINCT_READER")
            phases.append({"leaf":leaf,"reference":confirmed,"lease_original_continuous":True,"separate_receiver_original":True,
                "selected_meter":{key:api.budget.snapshot()[key]-start[key] for key in ("calls","read_requests","write_requests")}})
        need(publisher.index==lookup.index==len(intake_scope.pins)==3,"V895_PUBLISHED_COUNT")
    meter_after=api.budget.snapshot()
    require_fixture_closure(meter_before, meter_after, api.budget.retained)
    return {"schema":"g2-v895-physical-precommit-file-chain-diagnostic/1","state":"PASS_PHYSICAL_FIXTURE_HANDOFF_AND_FORMAL_REFUSAL",
            "actual_unapproved_plan_refusal":actual_refusal,"fixture_directory":str(FIXTURE),"guard":directory_ref,
            "actual_fixture_documents":phases,"checks":receipts,"ordinary_fixture_processes":1,"formal_native_starts":0,
            "protected_production_writes":0,"credential_reads":0,
            "fixture_scope_entry_live_handles":meter_before["live_handles"],
            "fixture_scope_exit_live_handles":meter_after["live_handles"],
            "fixture_scope_created_files":meter_after["created_files"]-meter_before["created_files"],
            "role_meter_before_last_output":meter_after}


def main():
    need(len(sys.argv)==4 and HERE.name==ROOT_NAME and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and sys.flags.utf8_mode,"V895_FROZEN_ROLE_SCOPE")
    cfg=json.loads(exact({"path":str(HERE/"inputs.json"),"bytes":int(sys.argv[1]),"sha256":sys.argv[2]}))
    console=cfg["console"]
    need(os.getppid()==console["pid"] and cfg["role_source_sha256"]==sys.argv[3] and not FIXTURE.exists(),"V895_CONSOLE_OR_FIXTURE")
    helper_ref=cfg["V873_role_helpers"]
    helpers=load_module(helper_ref,"helpers")
    roster=cfg["protected"]
    sdk=load_module(roster["WindowsHostSDK"],"sdk")
    values=sdk.default_limits()
    values["R2"].update(work_calls=2048,work_read_bytes=2*1024*1024,tail_calls=256,tail_read_bytes=512*1024)
    values["R3"]["handles"]=32
    values["R4"].update(directories=1,files=3)
    values["R6"]["write_bytes"]=131072
    api=sdk.Win32(sdk.new_budget(values))
    origin=sdk.verified_admin(api,job_free=True)["process"]
    with ExitStack() as held:
        api.budget.charge("open_exact_fixture_console_query_wait")
        parent=held.enter_context(sdk.OwnedHandle(api,api.OpenProcess(0x101000,False,console["pid"]),"console-original"))
        current=api.fingerprint(parent,expected_pid=console["pid"])
        need(str(current["created"])==console["created"] and current["image"]==console["image"]
             and not current["in_job"] and not current["exited"],"V895_CONSOLE_ORIGINAL")
        ordinary=held.enter_context(api.linked_ordinary_token())
        modules={role:helpers.startup_source(sdk,api,held,ordinary,role,roster[role]) for role in MODULES}
        result=read_fixture_chain(sdk,api,origin,cfg,modules)
    need(api.budget.live_handles==0 and not api.budget.retained,"V895_FINAL_CLOSE")
    result.update(child_original=origin,terminal_child_meter_before_report=api.budget.snapshot())
    raw=sdk.canonical(result)+b"\n"
    need(len(raw)<=8192,"V895_RESULT_WIDTH")
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()
    return 0


if __name__=="__main__":
    try:
        raise SystemExit(main())
    except (ValueError,OSError,TypeError,KeyError) as error:
        print(json.dumps({"state":"UNKNOWN_NO_RETRY","issue":str(error)[:210]}),file=sys.stderr,flush=True)
        raise SystemExit(2)
