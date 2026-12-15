"""Read protected documents offered by an independently admitted authority.

The reference supplier is supplied by the qualified caller. This layer verifies
the referenced physical documents. It does not authenticate the supplier or
issue a Grant, a Commit, or a START decision.
"""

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
    """Adapt separately offered references to the V643 document methods.

    supplier.manifest_ref(issuer_birth, entry_birth, deadline_ns) returns one reference.
    supplier.commit_refs(manifest_ref, birth_ref, deadline_ns) returns two references.
    supplier.start_decision(commit_event, deadline_ns) returns a reference and the
    independent decision body. V642 performs the actual same-handle START read.
    """

    def __init__(self, session, supplier, directory_reference):
        self.session = session
        self.supplier = supplier
        self.directory_reference = directory_reference
        self.phase = "manifest"
        self.file_ids = set()

    def advance(self, expected, next_phase, deadline):
        require(self.phase == expected, "DOCUMENT_INTAKE_ORDER")
        self.phase = next_phase
        self.require_time(deadline)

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

    def manifest(self, issuer_birth, entry_birth, deadline_ns):
        self.advance("manifest", "commit", deadline_ns)
        require(issuer_birth == self.session.issuer_birth and entry_birth == self.session.entry_birth,
                "DOCUMENT_INTAKE_LIVE_BIRTH_REFERENCES")
        self.pin_directory()
        offered = self.supplier.manifest_ref(issuer_birth, entry_birth, deadline_ns)
        return self.read_file(offered, "manifest.json", 32768, deadline_ns)

    def commit_bundle(self, manifest_ref, birth_ref, deadline_ns):
        self.advance("commit", "start", deadline_ns)
        birth_id = birth_ref.get("identity")
        require(manifest_ref.get("identity") in self.file_ids and hex_field(birth_id, 48)
                and birth_id not in self.file_ids, "DOCUMENT_INTAKE_BIRTH_REFERENCE")
        self.file_ids.add(birth_id)
        plan, commit = self.supplier.commit_refs(manifest_ref, birth_ref, deadline_ns)
        plan_ref, plan_body = self.read_file(plan, "execution_plan.json", 32768, deadline_ns)
        commit_ref, commit_body = self.read_file(commit, "issuer_commit.json", 8192, deadline_ns)
        return plan_ref, plan_body, commit_ref, commit_body

    def start_decision(self, native_commit, deadline_ns):
        self.advance("start", "closed", deadline_ns)
        session = self.session
        require(session.committed and session.commit_identity in self.file_ids
                and native_commit.get("event") == "COMMIT_OBSERVED"
                and type(native_commit.get("entry_resumes")) is int and native_commit["entry_resumes"] == 0
                and native_commit.get("commit_sha256") == session.commit_sha
                and hex_field(native_commit.get("challenge"), 64)
                and native_commit["challenge"] == session.challenge, "DOCUMENT_INTAKE_ACTUAL_COMMIT")
        reference, body = self.supplier.start_decision(native_commit, deadline_ns)
        reference = self.file_reference(reference, "independent_start_approval.json", 8192)
        self.require_time(deadline_ns)
        return reference, body
