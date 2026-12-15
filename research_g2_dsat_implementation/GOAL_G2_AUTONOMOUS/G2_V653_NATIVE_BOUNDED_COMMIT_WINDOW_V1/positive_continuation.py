"""Continue a retained observer session with independently supplied documents.

The caller supplies the existing original-stream ACK receiver and an admitted
document source. The document source must verify the protected files and the
authority for their contents before supplying each reference and decoded body.
This module neither launches a role nor creates an approval.
"""

from pathlib import Path


SCENARIO = "R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE"
QUALIFICATION_FIELDS = ("full_G4", "full_B_H", "all_R1_R8", "remaining_one_attempt", "all_owners_priced")


def require(value, issue):
    if not value:
        raise ValueError(issue)


def hex_field(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


def bound_reference(reference, directory, leaf, limit):
    require(type(reference) is dict and reference.get("path") == str(directory / leaf)
            and type(reference.get("bytes")) is int and 0 < reference["bytes"] <= limit
            and hex_field(reference.get("identity"), 48) and hex_field(reference.get("sha256"), 64),
            "POSITIVE_DOCUMENT_REFERENCE:" + leaf)
    return reference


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


def continue_positive(session, observe_original_ack, documents, terminal_timeout_ms):
    """Consume a manifest, a post-birth commit bundle, then an independent decision.

    documents.manifest(issuer_birth, entry_birth, deadline_ns) returns (ref, body).
    documents.commit_bundle(manifest_ref, birth_ref, deadline_ns) returns
    (plan_ref, plan_body, commit_ref, commit_body).
    documents.start_decision(native_commit_event, deadline_ns) returns (ref, body).
    None of the methods are called until their preceding boundary has passed.
    """
    try:
        require(session.created and session.entry is not None and not session.pending and not session.committed
                and not getattr(session, "positive_continuation_entered", False),
                "POSITIVE_CONTINUATION_ALREADY_ENTERED_OR_UNBOUND")
        session.positive_continuation_entered = True
        deadline = min(session.approval_until_ns, session.api.budget.work_until_ns)
        commit_deadline = min(session.commit_until_ns, deadline)
        require(type(terminal_timeout_ms) is int and terminal_timeout_ms > 0
                and session.sdk.moment_ns() < commit_deadline, "POSITIVE_CONTINUATION_WINDOW")

        acknowledgment = observe_original_ack(session)
        event = acknowledgment.get("event") if type(acknowledgment) is dict else None
        require(type(event) is dict and event.get("event") == "ENTRY_ORIGINAL_ACK_VERIFIED"
                and same_birth(event, session.issuer_birth, "issuer_pid", "issuer_created")
                and same_birth(event, session.entry_birth, "entry_pid", "entry_created"),
                "POSITIVE_ORIGINAL_ACK_REQUIRED")
        manifest_ref, manifest = documents.manifest(session.issuer_birth, session.entry_birth, commit_deadline)
        bound_reference(manifest_ref, session.directory, "manifest.json", 32768)
        check_manifest(manifest, session)
        require(session.sdk.moment_ns() < commit_deadline, "POSITIVE_MANIFEST_DEADLINE")
        birth_ref = session.seal_birth_receipt(manifest_ref["sha256"], SCENARIO)
        bound_reference(birth_ref, session.directory, "issuer_birth_receipt.json", 8192)
        require(birth_ref["identity"] != manifest_ref["identity"], "POSITIVE_BIRTH_MANIFEST_ALIAS")

        plan_ref, plan, commit_ref, commit = documents.commit_bundle(manifest_ref, birth_ref, commit_deadline)
        bound_reference(plan_ref, session.directory, "execution_plan.json", 32768)
        bound_reference(commit_ref, session.directory, "issuer_commit.json", 8192)
        require(len({item["identity"] for item in (plan_ref, commit_ref, manifest_ref, birth_ref)}) == 4,
                "POSITIVE_PRECOMMIT_DOCUMENT_ALIAS")
        check_plan(plan, session, manifest_ref, birth_ref)
        check_commit(commit, session, plan_ref)
        require(session.sdk.moment_ns() < commit_deadline, "POSITIVE_PRECOMMIT_DEADLINE")
        observed = session.commit(plan_ref, commit_ref)
        require(type(observed) is dict and observed.get("event") == "COMMIT_OBSERVED"
                and type(observed.get("entry_resumes")) is int and observed["entry_resumes"] == 0
                and hex_field(observed.get("challenge"), 64) and observed["challenge"] == session.challenge
                and observed.get("commit_sha256") == commit_ref["sha256"]
                and session.commit_identity == commit_ref["identity"] and session.committed,
                "POSITIVE_NATIVE_COMMIT_REQUIRED")

        require(session.sdk.moment_ns() < deadline, "POSITIVE_DECISION_WINDOW")
        approval_ref, approval_body = documents.start_decision(observed, deadline)
        bound_reference(approval_ref, session.directory, "independent_start_approval.json", 8192)
        require(len({item["identity"] for item in (plan_ref, commit_ref, manifest_ref, birth_ref, approval_ref)}) == 5
                and session.sdk.moment_ns() < deadline, "POSITIVE_INDEPENDENT_DECISION_BOUNDARY")
        session.start_after_decision(approval_ref, approval_body)
        require(session.start_issued, "POSITIVE_START_NOT_ISSUED")
        session.api.budget.cleanup = True
        result = session.finalize(terminal_timeout_ms)
        require(session.terminal, "POSITIVE_ORIGINAL_TERMINAL_UNKNOWN")
        return result
    except Exception as error:
        if session.created:
            return session.retain_unknown("positive_continuation:" + type(error).__name__ + ":" + str(error)[:128])
        raise
