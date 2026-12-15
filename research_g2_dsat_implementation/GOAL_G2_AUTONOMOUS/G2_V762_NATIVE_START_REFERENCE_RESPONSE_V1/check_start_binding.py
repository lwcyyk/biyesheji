"""Check the START response format with inert decisions and no live dispatch."""

import ast
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import runpy
from types import MethodType, SimpleNamespace as Box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
FIXTURE = CODE / "inert_frame_fixture"
STAMP = 134411094075636605
ISSUER, ENTRY, OBSERVER = ({"pid": pid, "created": STAMP} for pid in (201, 202, 203))
COMMIT = {"identity": "4" * 48, "sha256": "1" * 64}
OBSERVED = {"event": "COMMIT_OBSERVED", "entry_resumes": 0, "commit_sha256": COMMIT["sha256"],
            "challenge": "2" * 64}
MODE = "g2-protected-start-reference/1"


def need(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def exact(path, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    need(len(raw) <= 262144 and sha256(raw).hexdigest() == digest, "V762_PIN:" + path.name)
    return raw


def module(path, digest):
    raw = exact(path, digest)
    state = {"__file__": str(path), "__name__": "_v762_frozen"}
    exec(compile(raw, str(path), "exec", dont_inherit=True), state)
    return state


def reference(raw):
    return {"path": str(FIXTURE / "independent_start_approval.json"), "identity": "3" * 48,
            "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def document(sdk, width):
    body = {"schema": "g2-live-issuer-independent-start/1", "decision": "APPROVE", "note": "",
            "commit_sha256": COMMIT["sha256"], "post_commit_challenge": OBSERVED["challenge"],
            **{f"{name}_{field}": row[field] if field == "pid" else str(row[field])
               for name, row in (("issuer", ISSUER), ("entry", ENTRY), ("observer", OBSERVER))
               for field in ("pid", "created")}}
    body["note"] = "x" * (width - len(sdk.canonical(body)))
    raw = sdk.canonical(body)
    need(len(raw) == width, "V762_FIXTURE_WIDTH")
    return raw


def response(sdk, records_type, server_type, raw, *, baseline):
    body = json.loads(raw)
    approval = reference(raw)
    offers, reads, writes = [], [], []

    def offer_start(review, deadline):
        need(review["commit_sha256"] == COMMIT["sha256"] and review["post_commit_challenge"] == OBSERVED["challenge"],
             "V762_FIXTURE_REVIEW_SCOPE")
        offers.append(review)
        return approval

    def read_file(offered, leaf, width, deadline):
        need(offered == approval and leaf == "independent_start_approval.json" and len(raw) <= width,
             "V762_FIXTURE_EXISTING_FILE_ADMISSION")
        reads.append(len(raw))
        return approval, body

    records = records_type(Box(directory=FIXTURE), None, lambda *args: None, lambda d, t: witness,
                           ISSUER, ENTRY, OBSERVER, offer_start=offer_start)
    witness = Box(observed_commit=lambda deadline: OBSERVED.copy())
    records.intake = Box(require_time=lambda deadline: None, read_file=read_file)
    records.phase, records.commit = "witness", COMMIT
    serialized = sdk.canonical({"action": "start_decision", "sequence": 3, "value": {"observed_commit": OBSERVED}})
    incoming = iter((len(serialized).to_bytes(4, "little"), serialized))
    transport = Box(sdk=sdk, api=Box(write=lambda pipe, value: writes.append(value)), pipe="fixture",
                    check_time=lambda deadline: None, maximum_polls=8, maximum_request=sdk.MAX_RECORD,
                    maximum_response=sdk.MAX_RECORD - 4, read_exact=lambda width, deadline: next(incoming))
    server = server_type(transport, records, FIXTURE, ISSUER, ENTRY)
    server.phase, server.sequence, server.commit = "start_decision", 2, COMMIT
    server.verify_observer = lambda: None
    if baseline:
        try:
            server.serve_next(1)
        except Exception as error:
            need(str(error) == "CC02_COMPLETE_SERIALIZED_CAPACITY" and not writes, "V762_BASELINE_CAPACITY")
        else:
            raise RuntimeError("V762_BASELINE_ACCEPTED")
        envelope = {"sequence": 3, "action": "start_decision", "status": "CONFIRMED",
                    "value": {"approval": approval, "body": body}}
        return {"body_bytes": len(raw), "response_body_bytes": len(sdk.canonical(envelope)), "writes": 0,
                "offered": len(offers), "original_full_body_reads": reads}
    server.serve_next(1)
    need(len(writes) == 1 and len(offers) == 1 and reads == [len(raw)], "V762_ONE_COMPLETE_REFERENCE_RESPONSE")
    frame = writes[0]
    width = int.from_bytes(frame[:4], "little")
    need(width == len(frame) - 4 <= sdk.MAX_RECORD - 4, "V762_WIRE_EXACT_WIDTH")
    return json.loads(frame[4:])["value"], {"body_bytes": len(raw), "response_body_bytes": width,
            "frame_bytes": len(frame), "writes": 1, "offered": 1, "original_full_body_reads": reads}


def consumer_function():
    path = CODE / "observer_driver.positive_v706.py"
    raw = exact(path, "8d70151d5df971f2c811ad9b0009aed9d617d4a793dcbf082ba26e9a05a9ba72")
    tree = ast.parse(raw, filename=str(path))
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "AuthorityReferenceChannel")
    method = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == "start_decision")
    isolated = ast.Module(body=[method], type_ignores=[])
    ns = {"require": need}
    exec(compile(isolated, str(path), "exec"), ns)
    return ns["start_decision"]


def observe(observer_type, approval, binding, content, *, mode):
    record = {"mode": mode, "opened": 0, "body_requested": 0, "native_start_frames_sent": 0,
              "modeled_start_requests": 0, "retained": None}

    def open_read(path, access, share):
        need(path == FIXTURE / "independent_start_approval.json" and access == 0x80020080 and share == 1,
             "V762_FIXED_OBSERVER_ORIGINAL_OPEN")
        record["opened"] += 1
        return ExitStack()

    def read_file(handle, count):
        if count == 1:
            return b""
        record["body_requested"] += count
        return content

    def send(frame):
        need(frame == {"op": "START", "approval": approval}, "V762_NATIVE_REQUEST_SHAPE")
        record["modeled_start_requests"] += 1

    def unknown(issue):
        record["retained"] = issue.rsplit(":", 1)[-1]

    issuer, entry = object(), object()
    api = Box(open=open_read, identity=lambda *a, **kw: {"identity": approval["identity"], "bytes": len(content)},
              descriptor=lambda handle: {"owner": "S-1-5-32-544", "protected": True, "raw": b"fixture"},
              allowed_mask=lambda *args: 0, source_end_identity=lambda *args: None, read=read_file,
              wait=lambda process, ms: mode == "entry_exited" and process is entry)
    with ExitStack() as held:
        fake = Box(directory=FIXTURE, sdk=Box(moment_ns=lambda: 3 if mode == "expired" else 1),
                   approval_until_ns=2, created=True, committed=True, commit_identity=COMMIT["identity"],
                   start_issued=False, api=api, held=held, ordinary=object(), pins=[],
                   challenge=OBSERVED["challenge"], commit_sha=COMMIT["sha256"], issuer_birth=ISSUER,
                   entry_birth=ENTRY, self_ref=OBSERVER, entry=entry, process=issuer,
                   send=send, retain_unknown=unknown, pipes=(None, Box(close=lambda: None)))
        fake.pin_start_decision = MethodType(observer_type.pin_start_decision, fake)
        observer_type.start_after_decision(fake, approval, binding)
        record["start_flag"] = fake.start_issued
    return record


def main():
    sdk_helper = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
    sdk, _ = module(sdk_helper, "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")["sdk_api"]()
    ancestor = module(CODE / "authority_reference_server_v647.py",
                      "9b5ef02e88d92c6109369405d3a9719fe510f15c509603826134a8740fa3eb6e")["AuthorityReferenceServer"]
    records_path = CODE / "authority_document_records_v722.py"
    route_path = ROOT / "G2_V755_PUBLICATION_READBACK_AND_PHYSICAL_ROUTE_V1/native_current_route.actual.json"
    route = json.loads(exact(route_path, "83a58ab04fdd138eba057ea51641c292cb2695012f5b5290daca3542b3db2578"))
    records_type = module(records_path, route["selected"]["AuthorityDocumentRecords"]["sha256"])["IndependentDocumentRecords"]
    server_type = runpy.run_path(str(HERE / "authority_reference_server_v762.py"))["AuthorityReferenceServer"]
    observer_type = runpy.run_path(str(HERE / "g2_native_live_observer_v762.py"))["LiveIssuerObservation"]
    consume = consumer_function()
    raw = document(sdk, 8180)
    old = response(sdk, records_type, ancestor, raw, baseline=True)
    value, new = response(sdk, records_type, server_type, raw, baseline=False)

    def exchange(action, next_phase, request, deadline):
        need((action, next_phase, request) == ("start_decision", None, {"observed_commit": OBSERVED}),
             "V762_DRIVER_REQUEST_COMPATIBILITY")
        return value

    approval, binding = consume(Box(exchange=exchange), OBSERVED, 1)
    need(binding == {"schema": MODE, "sha256": approval["sha256"]}, "V762_DRIVER_BINDING_COMPATIBILITY")
    normal = observe(observer_type, approval, binding, raw, mode="normal")
    need(normal["modeled_start_requests"] == 1 and normal["start_flag"] and normal["body_requested"] == 8180,
         "V762_COMPLETE_ORIGINAL_DOCUMENT_REQUIRED")
    stale = sdk.canonical({**json.loads(raw), "post_commit_challenge": "7" * 64})
    stale_ref = reference(stale)
    cases = [
        (observe(observer_type, approval, {**binding, "sha256": "0" * 64}, raw, mode="wrong_transport_digest"),
         "OBSERVER_START_DECISION_REFERENCE_BINDING", 0),
        (observe(observer_type, approval, json.loads(raw), raw, mode="old_body_echo"),
         "OBSERVER_START_DECISION_REFERENCE_BINDING", 0),
        (observe(observer_type, approval, binding, raw.replace(b"x", b"z", 1), mode="changed_disk_bytes"),
         "OBSERVER_START_DECISION_BYTES", 1),
        (observe(observer_type, stale_ref, {"schema": MODE, "sha256": stale_ref["sha256"]}, stale, mode="stale_challenge"),
         "OBSERVER_POST_COMMIT_DECISION_BODY", 1),
        (observe(observer_type, approval, binding, raw, mode="entry_exited"),
         "OBSERVER_START_DECISION_ORIGINALS_LIVE", 1),
        (observe(observer_type, approval, binding, raw, mode="expired"), "OBSERVER_POST_COMMIT_DECISION_EXPIRED", 0),
    ]
    for record, issue, opens in cases:
        need(record["retained"] == issue and record["opened"] == opens and
             not record["modeled_start_requests"] and not record["start_flag"], "V762_REFUSAL:" + record["mode"])
    data = {"state": "PASS_REFERENCE_ONLY_START_RESPONSE_CONTROLS", "baseline": old,
            "successor": new, "response_body_ceiling": sdk.MAX_RECORD - 4, "current_driver_method": "UNCHANGED",
            "observer_controls": [normal] + [row for row, _, _ in cases], "formal_native_starts": 0,
            "actual_native_start_frames_sent": 0, "protected_writes": 0,
            "scope": "Exact protected methods with modeled original handles, decision documents and pipe. No actual approvals."}
    with (HERE / "start_reference.controls.actual.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, indent=2)
        out.write("\n")
    print(data["state"])


if __name__ == "__main__":
    main()
