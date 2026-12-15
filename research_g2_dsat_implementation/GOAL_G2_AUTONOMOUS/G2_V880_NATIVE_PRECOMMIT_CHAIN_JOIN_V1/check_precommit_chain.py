"""Compose the frozen pre-Commit interfaces without a real publisher or document path."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace as Box


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def sha(body):
    return sha256(body).hexdigest()


def exact(ref):
    raw = Path(ref["path"]).read_bytes()
    assert len(raw) == ref["bytes"] and sha(raw) == ref["sha256"]
    return raw


def record(version):
    ledger = json.loads((ROOT / f"G2_{version}_PARTIAL_LEDGER_V1.json").read_bytes())
    assert ledger["state"] == "COMMITTED"
    return ledger["acceptance"], json.loads(exact(ledger["acceptance"]))


def load(ref):
    scope = {"__file__": ref["path"], "__name__": "_v880_bound_component"}
    exec(compile(exact(ref), ref["path"], "exec", dont_inherit=True), scope)
    return scope


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


def refusal(fn, issue):
    try:
        fn()
    except ValueError as error:
        assert str(error) == issue, str(error)
    else:
        raise AssertionError(issue + " unexpectedly accepted")


def case(modules, mode):
    publishing, lookup, wire, documents, handoff, model = modules
    path = publishing["BASE"] / "G2_NATIVE_FORMAL_ATTEMPT_000000"
    assert not path.exists()
    old = json.loads(exact(publishing["actual_draft"]))
    assert not old["dispatch_enabled"]
    model_base = canonical({"scope": "native-formal-positive-v693", "dispatch_enabled": True,
        "formal_native_starts": 0, "formal_native_remaining": 1, "run_directory": str(path),
        "formal_approved_resources": {k: {"model_only": True} for k in publishing["RESOURCE_KEYS"]},
        "issuer_formal_contract": {"state": "APPROVED", "formal_resources_approved": True,
                                   "formal_P_creates_allowed": 1}})
    issuer, entry, observer = ({"pid": 400 + n, "created": 900 + n} for n in range(3))
    ctx = {k: v for role, birth in (("issuer", issuer), ("entry", entry), ("observer", observer))
           for k, v in ((role + "_pid", birth["pid"]), (role + "_created", str(birth["created"])))}
    def meta(leaf, body):
        return {"path": str(path / leaf), "identity": sha(str(path / leaf).encode())[:48],
                "bytes": len(body), "sha256": sha(body)}
    manifest = canonical({"schema": "g2-supervised-native-attempt/1", "approved": True, "runs": 1,
        "automatic_reruns": 0, "control_root": str(path), "entry_authority": dict(entry, created=str(entry["created"])),
        "source_issuer_instance": dict(issuer, created=str(issuer["created"])), "test_model_only": True})
    manifest_ref = meta("manifest.json", manifest)
    birth = canonical({"schema": "g2-independent-issuer-birth/1", "manifest_sha256": manifest_ref["sha256"], **ctx})
    birth_ref = meta("issuer_birth_receipt.json", birth)
    plan = canonical({"schema": "g2-qualified-formal-execution-plan/1", "approved": True, "genuine_Grant_issued": True,
        "runs": 1, "automatic_reruns": 0, "entry_authority": dict(entry, created=str(entry["created"])),
        "qualification": dict.fromkeys(documents["QUALIFICATION_FIELDS"], True), "manifest": manifest_ref,
        "independent_issuer_birth_receipt": birth_ref, "test_model_only": True})
    plan_ref = meta("execution_plan.json", plan)
    commit = canonical({"schema": "g2-live-issuer-commit/1", "state": "COMMITTED", "plan_sha256": plan_ref["sha256"],
                        **ctx, "test_model_only": True})
    bodies = dict(zip(("manifest.json", "execution_plan.json", "issuer_commit.json"), (manifest, plan, commit), strict=True))

    class Original(model["Lease"]):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self.close()

    class SharedDisk(model["ModelApi"]):
        def __init__(self):
            super().__init__(path, fail_write=mode == "first_short_write")
            self.store[path / "issuer_birth_receipt.json"] = birth
            self.reads = []
            self.receiver = []
            self.root = Original(path, "a" * 48, None, self.store)
            self.reader_root = Original(path, "a" * 48, None, self.store)

        def identity(self, handle, name, **opts):
            if opts.get("directory"):
                assert handle is self.root or handle is self.reader_root
                return {"identity": "a" * 48, "directory": True, "bytes": 0}
            return super().identity(handle, name, **opts)

        def open(self, name, access, *, share, create=False, sddl=None, directory=False):
            if directory:
                return self.reader_root
            lease = super().open(name, access, share=share, create=create, sddl=sddl)
            return Original(lease.path, lease.file_id, lease.mode, lease.store)

        def receiver_open(self, name, access, **opts):
            handle = self.open(name, access, **opts)
            if not opts.get("directory"):
                self.receiver.append(handle)
            return handle

        def read(self, handle, width):
            assert not handle.closed
            content = self.store[handle.path]
            data = content[handle.position:handle.position + width]
            handle.position += len(data)
            owner = "receiver" if handle in self.receiver else "publisher"
            self.reads.append({"owner": owner, "leaf": handle.path.name, "request": width, "returned": len(data)})
            if mode == "changed_receiver_bytes" and owner == "receiver" and data:
                return data[:-1] + bytes([data[-1] ^ 1])
            return data

    api = SharedDisk()
    sdk = Box(moment_ns=lambda: 1, canonical=canonical)
    directory = {"path": str(path), "identity": "a" * 48, "descriptor_sha256": "d" * 64, "ordinary_maximum": 0}
    ordinary = Box(closed=False)
    signer = object()
    def decision(leaf, request, _):
        data = bodies[leaf]
        return {"body": data, "decision": signer, "binding": {"leaf": leaf, "request_sha256": request,
            "approved_base_sha256": sha(model_base), "bytes": len(data), "sha256": sha(data)}}
    def admit_doc(binding, value, _):
        return value is signer and not (mode == "deny_plan" and binding["leaf"] == "execution_plan.json")
    publisher = publishing["AuthorizedDocumentHandoff"](sdk, api, directory_original=api.root,
        directory_reference=directory, ordinary=ordinary, handoff_type=handoff["FileWriteHandoff"],
        verify_publisher=lambda: True, verify_admitted_base=lambda b, digest: b == model_base and digest == sha(b),
        verify_document_approval=admit_doc, receive_authorized_body=decision,
        exact_plan=model_base, exact_plan_digest=sha(model_base))
    publisher_birth = {"pid": 800, "created": 909, "in_job": False}
    registration = Box(live_shape=lambda value: value == publisher_birth, verify_original=lambda *args: publisher_birth.copy())
    def verify_model_lease(_, lease):
        if lease.mode != (0x80020080, 1):
            raise ValueError("MODEL_LEASE")
    lookup["require_read_lease"] = verify_model_lease
    acquired = lookup["PublishedPrecommitLookup"](sdk, api, registration, directory_original=api.root,
        directory_ref=directory, ordinary=ordinary, publisher_original=Box(closed=False), publisher_birth=publisher_birth,
        receive_publication=publisher)
    wire["CONTROL"], wire["CTX"] = path, ctx
    transport = wire["Duplex"](wire["V645"], wire["definitions"], "old_request" if mode == "stale_reply" else None)
    transport.accept.lookup_issued = acquired
    receiver = Box(identity=api.identity, descriptor=api.descriptor, allowed_mask=api.allowed_mask,
                   open=api.receiver_open, read=api.read, source_end_identity=api.source_end_identity)
    start_calls = []
    def forbidden(*_):
        start_calls.append(True)
        raise ValueError("MODEL_FORBIDDEN_WITNESS_OR_START")

    with ExitStack() as held:
        session = Box(sdk=sdk, api=receiver, held=held, ordinary=ordinary, directory=path, pins=[], namespace_pins=[], approval_until_ns=100)
        authority = documents["IndependentDocumentRecords"](session, directory, transport.offer, forbidden,
                                                             issuer, entry, observer, offer_start=forbidden)
        if mode == "positive":
            assert authority.manifest_ref(99) == manifest_ref
            assert authority.commit_refs(manifest_ref, birth_ref, 99) == (plan_ref, meta("issuer_commit.json", commit))
            refusal(lambda: authority.start_decision({}, 99), "AUTHORITY_RECORD_ORDER")
            assert authority.phase == "witness" and len(session.pins) == 4
            expected = (3, 6, 8)
        elif mode == "deny_plan":
            assert authority.manifest_ref(99) == manifest_ref
            refusal(lambda: authority.commit_refs(manifest_ref, birth_ref, 99), "PRECOMMIT_PUBLISH_DECISION_BINDING")
            expected = (1, 2, 4)
        elif mode == "stale_reply":
            refusal(lambda: authority.manifest_ref(99), "PRECOMMIT_REPLY_REQUEST_MISMATCH")
            expected = (1, 2, 0)
        elif mode == "changed_receiver_bytes":
            refusal(lambda: authority.manifest_ref(99), "DOCUMENT_INTAKE_FILE_BYTES:manifest.json")
            expected = (1, 2, 2)
        else:
            refusal(lambda: authority.manifest_ref(99), "TEST_FIRST_SHORT_WRITE")
            assert len(publisher.handoffs) == 1 and not publisher.handoffs[0].writer.closed
            expected = (1, 0, 0)
        assert not start_calls
        counts = (sum(entered[-1] for entered in api.opens), sum(r["owner"] == "publisher" for r in api.reads),
                  sum(r["owner"] == "receiver" for r in api.reads))
        assert counts == expected, (mode, counts, expected)
        if mode != "positive":
            refusal(lambda: authority.manifest_ref(99), "AUTHORITY_RECORD_ORDER")
        for step in publisher.handoffs:
            if step.lease is not None:
                assert not step.lease.closed and step.writer.closed and step.bridge.closed
    assert all(handle.closed for handle in api.receiver)
    assert not path.exists()
    return {"case": mode, "creates": counts[0], "publisher_body_and_eof_calls": counts[1],
            "receiver_body_and_eof_calls": counts[2], "body_and_eof_requests": api.reads,
            "wire_bytes": transport.sizes, "witness_or_start_callbacks": len(start_calls)}


def main():
    refs = {}
    for version, key in (("V875", "candidate"), ("V878", "candidate"), ("V879", "candidate")):
        _, latest = record(version)
        refs[version] = latest[key]
    _, v875 = record("V875")
    _, v879 = record("V879")
    _, v868 = record("V868")
    _, v872 = record("V872")
    roster = json.loads(exact(v872["current_site_roster"]))["role_files"]
    wire = load(v875["static_checker"])
    wire["V645"] = load(roster["AuthorityReferenceChannel"])["AuthorityReferenceChannel"]
    wire["definitions"] = load(refs["V875"])
    publishing = load(refs["V879"])
    publishing["actual_draft"] = v868["rebound_unapproved_base"]
    modules = (publishing, load(refs["V878"]), wire, load(roster["AuthorityDocumentRecords"]),
               load(roster["ContinuousProtectedPlan"]), load(v879["test_source"]))
    results = [case(modules, mode) for mode in ("positive", "stale_reply", "first_short_write", "changed_receiver_bytes", "deny_plan")]
    result = {"schema": "g2-v880-native-precommit-chain-model/1", "state": "PASS_JOINED_PRECOMMIT_PUBLICATION_AND_INDEPENDENT_INTAKE",
              "pinned_candidates": refs, "protected_V722": roster["AuthorityDocumentRecords"],
              "protected_V736": roster["ContinuousProtectedPlan"], "protected_V645": roster["AuthorityReferenceChannel"],
              "model_cases": results, "actual_documents_issued": 0, "protected_writes": 0,
              "formal_native_starts": 0, "runtime_scope": "Models only for peer, operator authority and file system."}
    with (HERE / "precommit_chain.controls.actual.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({"state": result["state"], "body_counts": [{k: row[k] for k in (
        "case", "creates", "publisher_body_and_eof_calls", "receiver_body_and_eof_calls")} for row in results]}))


if __name__ == "__main__":
    main()
