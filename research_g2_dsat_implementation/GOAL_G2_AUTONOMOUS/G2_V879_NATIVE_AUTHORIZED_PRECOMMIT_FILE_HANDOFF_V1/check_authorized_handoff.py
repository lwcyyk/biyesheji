"""Exercise authorization and V736 handoff without creating real control documents."""

from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace as Box


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CANDIDATE = HERE / "authorized_document_handoff.py"


def digest(body):
    return sha256(body).hexdigest()


def pinned(row):
    raw = Path(row["path"]).read_bytes()
    assert len(raw) == row["bytes"] and digest(raw) == row["sha256"]
    return raw


def load(path, raw):
    scope = {}
    exec(compile(raw, str(path), "exec", dont_inherit=True), scope)
    return scope


def refusal(action, issue):
    try:
        action()
    except ValueError as error:
        assert str(error) == issue, str(error)
    else:
        raise AssertionError(issue + " unexpectedly accepted")


class Lease:
    def __init__(self, path, file_id, mode, store):
        self.path, self.file_id, self.mode, self.store = path, file_id, mode, store
        self.closed = False
        self.position = 0

    def close(self):
        assert not self.closed
        self.closed = True


class ModelApi:
    def __init__(self, directory, fail_write=False):
        self.root = Box(closed=False)
        self.directory = directory
        self.store = {}
        self.opens = []
        self.write_sizes = []
        self.fail_write = fail_write
        self.budget = Box(work_until_ns=100)

    def identity(self, handle, path, **opts):
        assert not handle.closed
        if opts.get("directory"):
            assert path == self.directory and handle is self.root
            return {"identity": "a" * 48, "directory": True, "bytes": 0}
        assert handle.path == path
        return {"identity": handle.file_id, "directory": False, "bytes": len(self.store[path])}

    def descriptor(self, _):
        return {"owner": "S-1-5-32-544", "protected": True, "sha256": "d" * 64, "raw": b"MODEL"}

    def allowed_mask(self, *args):
        return 0

    def open(self, path, access, *, share, create=False, sddl=None):
        assert path.parent == self.directory
        self.opens.append((str(path), access, share, create))
        if create:
            assert path not in self.store and share == 1 and access == 0xC0020080 and sddl.startswith("O:BA")
            self.store[path] = b""
        else:
            assert path in self.store and share in (1, 3) and access == 0x80020080
        return Lease(path, digest(str(path).encode())[:48], (access, share), self.store)

    def write(self, handle, body):
        assert not handle.closed and handle.mode == (0xC0020080, 1)
        self.write_sizes.append(len(body))
        if self.fail_write:
            self.store[handle.path] += body[:1]
            raise ValueError("TEST_FIRST_SHORT_WRITE")
        self.store[handle.path] += body

    def flush(self, handle):
        assert not handle.closed

    def source_end_identity(self, handle, expected):
        assert self.identity(handle, handle.path) == expected


def main():
    component = CANDIDATE.read_bytes()
    candidate = load(CANDIDATE, component)
    origin = json.loads((ROOT / "G2_V872_PARTIAL_ACCEPTANCE_V1.json").read_bytes())
    roster = json.loads(pinned(origin["current_site_roster"]))
    protected = roster["role_files"]["ContinuousProtectedPlan"]
    definitions = load(protected["path"], pinned(protected))
    handoff_type = definitions["FileWriteHandoff"]
    original_base = json.loads((ROOT / "G2_V868_PARTIAL_ACCEPTANCE_V1.json").read_bytes())["rebound_unapproved_base"]
    before = pinned(original_base)
    verify_publisher = lambda: True
    sdk = Box(moment_ns=lambda: 1)
    directory = candidate["BASE"] / "G2_NATIVE_FORMAL_ATTEMPT_000000"
    assert not directory.exists()
    ref = {"path": str(directory), "identity": "a" * 48, "descriptor_sha256": "d" * 64, "ordinary_maximum": 0}
    accepted_base = json.dumps({"scope": "native-formal-positive-v693", "dispatch_enabled": True,
        "formal_native_starts": 0, "formal_native_remaining": 1, "run_directory": str(directory),
        "formal_approved_resources": {k: {"fixture_only": True} for k in candidate["RESOURCE_KEYS"]},
        "issuer_formal_contract": {"state": "APPROVED", "formal_resources_approved": True,
                                   "formal_P_creates_allowed": 1}}, sort_keys=True).encode()
    request = "b" * 64
    sample = b"G2 FIXTURE ONLY" * 666
    def response(leaf, request_sha, _):
        binding = {"leaf": leaf, "request_sha256": request_sha, "approved_base_sha256": digest(accepted_base),
                   "bytes": len(sample), "sha256": digest(sample)}
        return {"body": sample, "decision": "MODEL_DECISION", "binding": binding}
    def issuer(api, supply, verify=lambda *args: True, raw=accepted_base):
        return candidate["AuthorizedDocumentHandoff"](
            sdk, api, directory_original=api.root, directory_reference=ref, ordinary=Box(closed=False),
            handoff_type=handoff_type, verify_publisher=verify_publisher,
            verify_admitted_base=lambda body, sha: body == accepted_base and sha == digest(accepted_base),
            verify_document_approval=verify, receive_authorized_body=supply, exact_plan=raw, exact_plan_digest=digest(raw),
        )

    unapproved = ModelApi(directory)
    refusal(lambda: issuer(unapproved, response, raw=before), "PRECOMMIT_PUBLISH_FORMAL_SCOPE")
    assert not unapproved.opens
    stale = ModelApi(directory)
    rejected = issuer(stale, lambda leaf, _, due: response(leaf, "c" * 64, due))
    refusal(lambda: rejected("manifest.json", request, 99), "PRECOMMIT_PUBLISH_DECISION_BINDING")
    refusal(lambda: rejected("manifest.json", request, 99), "PRECOMMIT_PUBLISH_ALREADY_SPENT")
    assert not stale.opens

    denied = ModelApi(directory)
    forbidden = issuer(denied, response, verify=lambda *_: False)
    refusal(lambda: forbidden("manifest.json", request, 99), "PRECOMMIT_PUBLISH_DECISION_BINDING")
    assert not denied.opens

    partial = ModelApi(directory, fail_write=True)
    pending = issuer(partial, response)
    refusal(lambda: pending("manifest.json", request, 99), "TEST_FIRST_SHORT_WRITE")
    refusal(lambda: pending("manifest.json", request, 99), "PRECOMMIT_PUBLISH_ALREADY_SPENT")
    assert len(partial.opens) == len(pending.handoffs) == 1 and not pending.handoffs[0].writer.closed
    assert pending.handoffs[0].lease is None and len(next(iter(partial.store.values()))) == 1

    normal = ModelApi(directory)
    fixed = (sample, sample, b"G2 COMMIT MARKER FOR IN-MEMORY TEST")
    bindings = []
    def supplied(leaf, request_sha, _):
        body = fixed[len(bindings)]
        binding = {"leaf": leaf, "request_sha256": request_sha, "approved_base_sha256": digest(accepted_base),
                   "bytes": len(body), "sha256": digest(body)}
        bindings.append(binding.copy())
        return {"body": body, "decision": "MODEL_ONLY", "binding": binding}
    successful = issuer(normal, supplied, verify=lambda binding, token, _: binding == bindings[-1] and token == "MODEL_ONLY")
    returned = [successful(leaf, request, 99) for leaf, _ in candidate["PRECOMMIT"]]
    assert len(normal.opens) == 9 and sum(entered[-1] for entered in normal.opens) == 3
    assert all(result["lease"] is step.lease and not step.lease.closed and step.writer.closed and step.bridge.closed
               for result, step in zip(returned, successful.handoffs, strict=True))
    assert all(normal.store[result["lease"].path] == body for result, body in zip(returned, fixed, strict=True))
    refusal(lambda: successful("independent_start_approval.json", request, 99), "PRECOMMIT_PUBLISH_ALREADY_SPENT")
    assert not directory.exists()
    record = {"schema": "g2-v879-exact-doc-handoff-controls/1", "state": "PASS_V736_MODEL_HANDOFF_REAL_UNAPPROVED_BASE_REFUSAL",
              "candidate_sha256": digest(component), "protected_V736": protected, "actual_unapproved_base": original_base,
              "actual_unapproved_create_calls": 0, "stale_create_calls": 0, "denied_create_calls": 0,
              "first_short_write_model": {"create_calls": 1, "bytes_retained": 1, "writer_retained": True, "retry": "REFUSED"},
              "normal_model": {"ordered_documents": list(normal.store.keys()), "creates": 3,
                               "protected_style_open_calls": len(normal.opens), "writes": normal.write_sizes,
                               "read_compatible_leases_returned": len(returned)},
              "documents_issued": 0, "protected_writes": 0, "formal_native_starts": 0}
    with (HERE / "authorized_handoff.controls.actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2, default=str)
        stream.write("\n")
    print(json.dumps({"state": record["state"], "normal_model": record["normal_model"],
                      "first_short_write_model": record["first_short_write_model"]}, default=str))


if __name__ == "__main__":
    main()
