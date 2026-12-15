from hashlib import sha256
import json
from pathlib import Path


def require(value, issue):
    if not value:
        raise ValueError(issue)


def hex_field(value, length):
    return type(value) is str and len(value) == length and all(c in "0123456789abcdef" for c in value)


def unique_members(items):
    value = dict(items)
    require(len(value) == len(items), "DOCUMENT_INTAKE_DUPLICATE_MEMBER")
    return value


class ProtectedDocumentIntake:
    def __init__(self, session, supplier, directory_reference):
        self.session = session
        self.supplier = supplier
        self.directory_reference = directory_reference
        self.phase = "manifest"
        self.file_ids = set()

    def require_time(self, deadline):
        require(self.session.sdk.moment_ns() < deadline <= self.session.approval_until_ns,
                "DOCUMENT_INTAKE_DEADLINE")

    def inspect_access(self, handle):
        descriptor = self.session.api.descriptor(handle)
        ordinary = self.session.api.allowed_mask(descriptor["raw"], self.session.ordinary)
        require(descriptor["protected"] and descriptor["owner"] in ("S-1-5-32-544", "S-1-5-18")
                and not ordinary & 0xD0156, "DOCUMENT_INTAKE_PROTECTION")
        return descriptor, ordinary

    def pin_directory(self):
        reference = self.directory_reference
        path = Path(self.session.directory)
        require(reference.get("path") == str(path) and hex_field(reference.get("identity"), 48)
                and hex_field(reference.get("descriptor_sha256"), 64), "DOCUMENT_INTAKE_DIRECTORY_REFERENCE")
        api = self.session.api
        handle = self.session.held.enter_context(api.open(path, 0x120081, directory=True, share=3))
        actual = api.identity(handle, path, directory=True)
        descriptor, ordinary = self.inspect_access(handle)
        require(actual["identity"] == reference["identity"] and descriptor["sha256"] == reference["descriptor_sha256"]
                and ordinary == reference.get("ordinary_maximum"), "DOCUMENT_INTAKE_DIRECTORY_ORIGINAL")
        self.session.namespace_pins.append((handle, {
            "path": str(path), "identity": actual["identity"],
            "descriptor_sha256": descriptor["sha256"], "ordinary_maximum": ordinary,
        }))
        self.file_ids.add(actual["identity"])

    def file_reference(self, reference, leaf, maximum):
        path = Path(self.session.directory) / leaf
        size = reference.get("bytes")
        identity = reference.get("identity")
        digest = reference.get("sha256")
        require(reference.get("path") == str(path) and type(size) is int and 0 < size <= maximum
                and hex_field(identity, 48) and hex_field(digest, 64) and identity not in self.file_ids,
                "DOCUMENT_INTAKE_FILE_REFERENCE:" + leaf)
        return {"path": str(path), "identity": identity, "bytes": size, "sha256": digest}

    def read_file(self, offered, leaf, maximum, deadline):
        self.require_time(deadline)
        reference = self.file_reference(offered, leaf, maximum)
        path = Path(reference["path"])
        api = self.session.api
        handle = self.session.held.enter_context(api.open(path, 0x80020080, share=1))
        actual = api.identity(handle, path, require_unique_link=True)
        self.inspect_access(handle)
        require(actual["identity"] == reference["identity"] and actual["bytes"] == reference["bytes"],
                "DOCUMENT_INTAKE_FILE_ORIGINAL:" + leaf)
        raw = api.read(handle, reference["bytes"])
        require(len(raw) == reference["bytes"] and not api.read(handle, 1)
                and sha256(raw).hexdigest() == reference["sha256"], "DOCUMENT_INTAKE_FILE_BYTES:" + leaf)
        api.source_end_identity(handle, actual)
        body = json.loads(raw, object_pairs_hook=unique_members)
        require(type(body) is dict, "DOCUMENT_INTAKE_OBJECT_REQUIRED:" + leaf)
        self.require_time(deadline)
        self.session.pins.append((handle, actual))
        self.file_ids.add(actual["identity"])
        return reference, body


QUALIFICATION_FIELDS = ("full_G4", "full_B_H", "all_R1_R8", "remaining_one_attempt", "all_owners_priced")


def same_reference(received, held):
    return type(received) is dict and all(received.get(name) == held[name]
                                         for name in ("path", "identity", "bytes", "sha256"))


def same_birth(document, birth, pid_key, time_key):
    return (type(document) is dict and type(document.get(pid_key)) is int and document[pid_key] == birth["pid"]
            and document.get(time_key) == str(birth["created"]))


def check_manifest(manifest, session):
    require(type(manifest) is dict and manifest.get("schema") == "g2-supervised-native-attempt/1"
            and manifest.get("approved") is True and manifest.get("runs") == 1
            and manifest.get("automatic_reruns") == 0
            and manifest.get("control_root") == str(session.directory)
            and same_birth(manifest.get("entry_authority"), session.entry_birth, "pid", "created")
            and same_birth(manifest.get("source_issuer_instance"), session.issuer_birth, "pid", "created"),
            "POSITIVE_MANIFEST_INSTANCE")


def check_plan(plan, session, manifest_reference, birth_reference):
    require(type(plan) is dict and plan.get("schema") == "g2-qualified-formal-execution-plan/1"
            and plan.get("approved") is True and plan.get("genuine_Grant_issued") is True
            and plan.get("runs") == 1 and plan.get("automatic_reruns") == 0
            and same_birth(plan.get("entry_authority"), session.entry_birth, "pid", "created"),
            "POSITIVE_PLAN_AUTHORITY")
    gates = plan.get("qualification")
    require(type(gates) is dict and all(gates.get(field) is True for field in QUALIFICATION_FIELDS),
            "POSITIVE_PLAN_QUALIFICATION")
    require(same_reference(plan.get("manifest"), manifest_reference)
            and same_reference(plan.get("independent_issuer_birth_receipt"), birth_reference),
            "POSITIVE_PLAN_BIRTH_RECEIPT_JOIN")


def check_commit(commit, session, plan_reference):
    require(type(commit) is dict and commit.get("schema") == "g2-live-issuer-commit/1"
            and commit.get("state") == "COMMITTED" and commit.get("plan_sha256") == plan_reference["sha256"]
            and same_birth(commit, session.entry_birth, "entry_pid", "entry_created")
            and same_birth(commit, session.issuer_birth, "issuer_pid", "issuer_created"),
            "POSITIVE_COMMIT_INSTANCE")

class IndependentDocumentRecords:
    """Expose only already issued protected originals to V647's reference server."""

    def __init__(self, authority_session, directory_reference, offer, witness_for_commit,
                 issuer_birth, entry_birth, observer_birth, *, offer_start):
        require(callable(offer) and callable(offer_start), "AUTHORITY_RECORD_SUPPLY_CALLBACKS")
        self.context = authority_session
        self.intake = ProtectedDocumentIntake(authority_session, None, directory_reference)
        self.offer = offer
        self.offer_start = offer_start
        self.witness_for_commit = witness_for_commit
        self.issuer_birth = issuer_birth.copy()
        self.entry_birth = entry_birth.copy()
        self.observer_birth = observer_birth.copy()
        self.phase = "manifest"
        self.manifest = None
        self.commit = None
        self.observed = None

    def advance(self, expected, deadline):
        require(self.phase == expected, "AUTHORITY_RECORD_ORDER")
        self.phase = "spent"
        self.intake.require_time(deadline)

    def issuance_context(self):
        return {
            "issuer_pid": self.issuer_birth["pid"],
            "issuer_created": str(self.issuer_birth["created"]),
            "entry_pid": self.entry_birth["pid"],
            "entry_created": str(self.entry_birth["created"]),
            "observer_pid": self.observer_birth["pid"],
            "observer_created": str(self.observer_birth["created"]),
        }

    def read_offered(self, leaf, width, deadline, **verified_references):
        request = self.issuance_context()
        request.update({name: reference.copy() for name, reference in verified_references.items()})
        offered = self.offer(leaf, request, deadline)
        require(type(offered) is dict, "AUTHORITY_RECORD_ISSUED_REFERENCE_REQUIRED")
        return self.intake.read_file(offered, leaf, width, deadline)

    def manifest_ref(self, deadline):
        self.advance("manifest", deadline)
        self.intake.pin_directory()
        reference, manifest = self.read_offered("manifest.json", 32768, deadline)
        check_manifest(manifest, self)
        self.manifest = reference
        self.phase = "commit"
        return reference.copy()

    @property
    def directory(self):
        return self.context.directory

    def commit_refs(self, manifest_ref, birth_ref, deadline):
        self.advance("commit", deadline)
        require(manifest_ref == self.manifest and type(birth_ref) is dict, "AUTHORITY_RECORD_MANIFEST_JOIN")
        birth, birth_body = self.intake.read_file(birth_ref, "issuer_birth_receipt.json", 8192, deadline)
        require(birth_body.get("schema") == "g2-independent-issuer-birth/1"
                and birth_body.get("manifest_sha256") == self.manifest["sha256"]
                and same_birth(birth_body, self.issuer_birth, "issuer_pid", "issuer_created")
                and same_birth(birth_body, self.entry_birth, "entry_pid", "entry_created")
                and same_birth(birth_body, self.observer_birth, "observer_pid", "observer_created"),
                "AUTHORITY_RECORD_ORIGINAL_BIRTH_JOIN")
        plan, plan_body = self.read_offered("execution_plan.json", 32768, deadline,
                                            manifest=self.manifest, issuer_birth_receipt=birth)
        check_plan(plan_body, self, self.manifest, birth)
        commit, commit_body = self.read_offered("issuer_commit.json", 8192, deadline,
                                                manifest=self.manifest, issuer_birth_receipt=birth,
                                                execution_plan=plan)
        check_commit(commit_body, self, plan)
        self.commit = commit
        self.phase = "witness"
        return plan.copy(), commit.copy()

    def observed_commit(self, deadline):
        self.advance("witness", deadline)
        witness = self.witness_for_commit(self.commit.copy(), deadline)
        event = witness.observed_commit(deadline)
        require(type(event) is dict and set(event) == {"event", "commit_sha256", "challenge", "entry_resumes"}
                and event["event"] == "COMMIT_OBSERVED" and event["commit_sha256"] == self.commit["sha256"]
                and hex_field(event["challenge"], 64) and type(event["entry_resumes"]) is int
                and event["entry_resumes"] == 0, "AUTHORITY_RECORD_NATIVE_WITNESS_JOIN")
        self.observed = event.copy()
        self.phase = "decision"
        return event.copy()

    def start_decision(self, observed, deadline):
        self.advance("decision", deadline)
        require(observed == self.observed, "AUTHORITY_RECORD_OBSERVATION_MISMATCH")
        review = {
            "commit_sha256": self.observed["commit_sha256"],
            "post_commit_challenge": self.observed["challenge"],
            "entry_resumes": self.observed["entry_resumes"],
            **self.issuance_context(),
        }
        offered = self.offer_start(review, deadline)
        require(type(offered) is dict, "AUTHORITY_RECORD_INDEPENDENT_DECISION_REFERENCE_REQUIRED")
        decision, body = self.intake.read_file(offered, "independent_start_approval.json", 8192, deadline)
        require(body.get("schema") == "g2-live-issuer-independent-start/1" and body.get("decision") == "APPROVE"
                and body.get("post_commit_challenge") == self.observed["challenge"]
                and body.get("commit_sha256") == self.observed["commit_sha256"]
                and same_birth(body, self.issuer_birth, "issuer_pid", "issuer_created")
                and same_birth(body, self.entry_birth, "entry_pid", "entry_created")
                and same_birth(body, self.observer_birth, "observer_pid", "observer_created"),
                "AUTHORITY_RECORD_INDEPENDENT_DECISION_BOUND")
        return decision.copy(), body.copy()

