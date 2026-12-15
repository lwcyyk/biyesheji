"""Check the activation transition with actual read-only file identities."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PUBLISHED = Path(r"D:\G2-CC02-FormalHostCode-V1")
TERMINAL = PUBLISHED / "g2_native_publication_v738.exit.json"
BIRTH = {"pid": 41000, "created": 134411097000000000, "exited": 0,
         "image": r"C:\Program Files\Python314\python.exe", "in_job": False}


def need(ok, label):
    if not ok:
        raise ValueError(label)


def pinned(path, digest):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == digest, "V756_FIXTURE_SOURCE_DIGEST")
    return raw


def helper():
    p = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
    body = pinned(p, "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")
    state = {"__file__": str(p), "__name__": "_v756_verified_anchor_definitions"}
    exec(compile(body, str(p), "exec"), state)
    return SimpleNamespace(**state)


def exact_entry():
    p = PUBLISHED / "manager_authority_entry.py"
    body = pinned(p, "c706a492578088478687d7607b839cde44887d5495f4ad52216eab966434ac9e")
    state = {"__file__": str(p), "__name__": "_v756_existing_v728_entry"}
    exec(compile(body, str(p), "exec"), state)
    return SimpleNamespace(**state)


class NoPlanReads:
    def __init__(self, actual):
        self.actual = actual
        self.budget = actual.budget
        self.opened = []

    def __getattr__(self, name):
        return getattr(self.actual, name)

    def open(self, path, access, **kwargs):
        self.opened.append(str(path))
        return self.actual.open(path, access, **kwargs)

    def read(self, *args, **kwargs):
        raise AssertionError("Receiver must preserve the existing full-read owner")


def run(sdk, native_api, ordinary, receiver_type, registration, parent_ref, target_ref, entry, fault):
    model = NoPlanReads(native_api)
    events = []
    manager, issuer, authority = BIRTH, {**BIRTH, "pid":41001}, {**BIRTH, "pid":41002}
    auth = SimpleNamespace(closed=False)
    endpoint = r"\\.\pipe\g2-native-authority-v670-" + "a"*32

    def administrator(api, *, job_free):
        need(api is model and job_free, "V756_FIXTURE_ADMIN_CHECK")
        events.append("actor_scope")
        return {"process": {**manager, "pid":41003} if fault == "wrong_manager" else manager}

    actor_api = SimpleNamespace(moment_ns=sdk.moment_ns, MAX_RECORD=sdk.MAX_RECORD,
                                verified_admin=administrator)

    def verify_authority(api, original, expected):
        need(api is model and original is auth and expected==authority, "V756_FIXTURE_AUTHORITY_ORIGINAL")
        events.append("authority_original")
        return authority.copy()

    def lane_step(operation, phase, deadline, value=None):
        events.append(phase)
        if operation == "receive":
            need(phase == "activate", "V756_FIXTURE_RECEIVE_PHASE")
            plan = target_ref.copy()
            if fault == "wrong_file_id":
                plan["identity"] = "0"*48
            if fault == "wrong_leaf":
                plan["path"] = str(TERMINAL.with_name("unexpected.json"))
            return {"plan":plan,"authority_birth":authority,
                    "control_endpoint": endpoint if fault!="wrong_authority_route" else endpoint+"b"}
        need(phase == "ack" and value == {"manager_birth":manager,"plan_sha256":target_ref["sha256"]},
             "V756_FIXTURE_ACK_BODY")
        if fault == "ack_failure":
            raise ValueError("V756_FIXTURE_ACK_UNKNOWN")

    class Endpoint:
        def __init__(self, sdk, api, name):
            need(api is model and name == endpoint, "V756_FIXTURE_CONTROL_NAME")
        def connect(self, held, authority_original, authority_birth, deadline):
            need(authority_original is auth and authority_birth == authority, "V756_FIXTURE_CONTROL_PEER")
            events.append("control_connected")
            return "model_control_pipe"

    channel = SimpleNamespace(sequence=0, phase="first")
    registrar = SimpleNamespace(register_issuer=lambda:None)
    transport = SimpleNamespace(AuthorityReferenceChannel=lambda *args,**kwargs:channel)

    def approved_manager(reference, authority_original, pipe, registrar_arg, issuer_arg):
        events.append("existing_manager_entry")
        need("ack" in events and reference==target_ref and authority_original is auth and pipe=="model_control_pipe"
             and registrar_arg is registrar and issuer_arg is registrar.register_issuer,
             "V756_CONSUMER_ORDER_OR_SCOPE")
        need(receiver.plan_original is not None and not receiver.plan_original.closed, "V756_FIXTURE_PLAN_CUSTODY")
        channel.sequence=2
        channel.phase=None
        return 2 if fault == "manager_failure" else 0

    reg = SimpleNamespace(live_shape=registration.live_shape, valid_endpoint=registration.valid_endpoint,
                          verify_original=verify_authority, AuthorityRegistrationClient=lambda bound:registrar)
    lane = SimpleNamespace(steps=(("receive","activate"),("send","ack")), peer_birth=issuer, api=model, step=lane_step)
    with ExitStack() as held:
        receiver=receiver_type(actor_api,model,held,lane=lane,manager_birth=manager,launcher_birth=issuer,
                               authority_original=auth,authority_birth=authority,registration=reg,control_name=endpoint,
                               parent_reference=parent_ref,ordinary_token=ordinary,expected_plan=TERMINAL,
                               entry_module=entry,endpoint_module=SimpleNamespace(ObserverAuthorityEndpoint=Endpoint),
                               channel_module=transport,manager_module=SimpleNamespace(run_positive_manager=approved_manager),
                               channel_limits={"maximum_request":2048,"maximum_response":2048,"maximum_polls":128,"interval_ns":1000000})
        deadline = min(native_api.budget.work_until_ns, sdk.moment_ns()+3_000_000_000)
        snapshot = native_api.budget.snapshot()
        actual = receiver.run_once(deadline)
        finished = native_api.budget.snapshot()
        try:
            receiver.run_once(deadline)
        except ValueError as e:
            need(str(e) == "MANAGER_ACTIVATION_ALREADY_SPENT", "V756_REPEAT_ISSUE")
        else:
            raise ValueError("V756_REPLAY_ACCEPTED")
        return {"fault":fault,"actual":actual,"events":events,"file_opened":model.opened,
                "observed_file_api_calls":finished["calls"]-snapshot["calls"],
                "observed_file_metadata_reads":finished["read_requests"]-snapshot["read_requests"],
                "explicit_plan_body_requests":0,"replay_refused":True,
                "plan_lease_retained":receiver.plan_original is not None and not receiver.plan_original.closed}


def main():
    support=helper()
    sdk,api=support.sdk_api()
    basis=json.loads((ROOT/"G2_V755_THREE_PROTECTED_RELEASES_CURRENT_ROUTE_ACTUAL_V1.json").read_bytes())
    route_ref=basis["Native_V738"]["current_physically_compiled_route"]
    route=json.loads(pinned(Path(route_ref["path"]),route_ref["sha256"]))
    need(route["state"]=="PASS_PHYSICAL_CURRENT_NATIVE_SOURCE_ROUTE_ONLY", "V756_FIXTURE_ROUTE_STATE")
    parent=json.loads((ROOT/"G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_V1/publication.actual.json").read_bytes())["parents"][-1]
    recorded=json.loads((ROOT/"G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_V1/independent_readback.actual.json").read_bytes())
    need(recorded["state"]=="PASS_INDEPENDENT_READBACK_CURRENT_STARTUP_COMPONENTS_ONLY", "V756_FIXTURE_RECEIPT_STATE")
    test_type=runpy.run_path(str(HERE/"manager_activation_receiver.py"))["ManagerActivationReceiver"]
    # The ordinary test uses the real, already-published witness as its inert JSON file.
    test_type.__init__.__globals__["LEAF"] = re.compile(re.escape(TERMINAL.name))
    regpath=PUBLISHED/"authority_witness_registration_v729.py"
    regraw=pinned(regpath,route["selected"]["AuthorityRegistration"]["sha256"])
    regglobals={"__file__":str(regpath),"__name__":"_v756_registrar_shape"}
    exec(compile(regraw,str(regpath),"exec"),regglobals)
    registration=SimpleNamespace(**regglobals)
    entry=exact_entry()
    with support.ordinary_actor(sdk,api) as (_actor,ordinary), ExitStack() as readonly:
        ref=readonly.enter_context(api.open(TERMINAL,0x80020080,share=1))
        metadata=api.identity(ref,TERMINAL)
        body=api.read(ref,metadata["bytes"])
        need(len(body)==metadata["bytes"] and not api.read(ref,1),"V756_INERT_WITNESS_EOF")
        actual={"path":str(TERMINAL),"identity":metadata["identity"],"bytes":metadata["bytes"],
                "sha256":sha256(body).hexdigest()}
        api.source_end_identity(ref,metadata)
        cases=[run(sdk,api,ordinary,test_type,registration,parent,actual,entry,mode) for mode in
               ("normal","wrong_manager","wrong_authority_route","wrong_leaf","wrong_file_id","ack_failure","manager_failure")]
    need(api.budget.live_handles==0 and not api.budget.retained,"V756_FIXTURE_CLOSE")
    need(cases[0]["actual"]["state"]=="MANAGER_RETURNED_CONTROL_ORIGINALS_HELD" and cases[0]["actual"]["ack_sent"],
         "V756_FIXTURE_NORMAL")
    for row in cases[1:6]:
        need(not row["actual"]["ack_sent"] and "existing_manager_entry" not in row["events"], "V756_FIXTURE_FALSE_RELEASE")
    need(cases[6]["actual"]["ack_sent"] and cases[6]["actual"]["state"]=="UNKNOWN_ORIGINALS_RETAINED_NO_RETRY"
         and cases[6]["actual"]["entry"]["manager_exit"]==2, "V756_ENTRY_FAILURE_PROPAGATION")
    need(cases[4]["actual"]["issue"]=="MANAGER_ACTIVATION_PLAN_ORIGINAL_CHANGED" and cases[4]["plan_lease_retained"],
         "V756_FILE_ID_REFUSAL")
    result={"state":"PASS_METADATA_AND_EXISTING_ENTRY_COMPOSITION_CONTROLS_ONLY",
            "scope":"Actual protected file metadata, real ordinary effective mask and exact V728 receiver; admin, issuer and manager execution are models. The inert file is the existing V738 publication witness.",
            "controls":cases,"formal_native_starts":0,"protected_writes":0}
    with (HERE/"receiver.controls.actual.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(result["state"])


if __name__ == "__main__":
    main()
