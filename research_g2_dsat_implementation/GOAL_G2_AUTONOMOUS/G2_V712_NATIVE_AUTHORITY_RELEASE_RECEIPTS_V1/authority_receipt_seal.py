"""Seal checked terminal evidence, then record the authority holder's release."""

from hashlib import sha256
from pathlib import Path


EVIDENCE_LEAF = "authority.terminal_evidence.json"
RELEASE_LEAF = "authority.custody_release.json"
RECORD_CAP = 32768


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


class AuthorityReceiptSeal:
    """The receipt parent is independently held outside the session holder."""

    def __init__(self, sdk, api, session_holder, receipt_parent, directory_ref, record_ref,
                 ordinary, private_sddl, deadline_ns):
        require(api.budget.cleanup is True and sdk.moment_ns() < deadline_ns <= api.budget.tail_until_ns,
                "AUTHORITY_RECEIPT_TAIL_WINDOW")
        self.sdk, self.api, self.session_holder = sdk, api, session_holder
        self.receipt_parent = receipt_parent
        self.directory = Path(directory_ref["path"])
        require(self.directory.is_absolute() and not receipt_parent.closed, "AUTHORITY_RECEIPT_PARENT")
        self.directory_ref = directory_ref.copy()
        self.record_ref = record_ref.copy()
        self.ordinary = ordinary
        self.private_sddl = private_sddl
        self.deadline_ns = deadline_ns
        self.evidence = self.release = None
        self.spent = False

    def check_tail(self):
        require(self.sdk.moment_ns() < self.deadline_ns, "AUTHORITY_RECEIPT_DEADLINE")

    def check_protection(self, handle, reference):
        descriptor = self.api.descriptor(handle)
        allowed = self.api.allowed_mask(descriptor["raw"], self.ordinary)
        require(descriptor["protected"] and descriptor["owner"] == reference["owner"]
                and descriptor["sha256"] == reference["descriptor_sha256"]
                and allowed == reference["ordinary_maximum"] and not allowed & 0xD0156,
                "AUTHORITY_RECEIPT_DACL")

    def publish(self, leaf, value):
        self.check_tail()
        require(not self.receipt_parent.closed, "AUTHORITY_RECEIPT_PARENT_RELEASED")
        directory = self.api.identity(self.receipt_parent, self.directory, directory=True)
        require(directory["identity"] == self.directory_ref["identity"], "AUTHORITY_RECEIPT_PARENT_CHANGED")
        self.check_protection(self.receipt_parent, self.directory_ref)
        raw = self.sdk.bounded_canonical(value, RECORD_CAP)
        path = self.directory / leaf
        with self.api.open(path, 0xc0020080, share=1, create=True, sddl=self.private_sddl) as created:
            facts = self.api.identity(created, path, require_unique_link=True)
            require(facts["bytes"] == 0, "AUTHORITY_RECEIPT_CREATE_NEW_NOT_EMPTY")
            self.check_protection(created, self.record_ref)
            for offset in range(0, len(raw), self.sdk.MAX_RECORD):
                self.check_tail()
                self.api.write(created, raw[offset:offset + self.sdk.MAX_RECORD], tail=True)
            self.check_tail()
            self.api.flush(created)
            self.api.source_end_identity(created, {**facts, "bytes": len(raw)})
        self.check_tail()
        return {"path": str(path), "identity": facts["identity"], "bytes": len(raw),
                "sha256": sha256(raw).hexdigest(), "original_close_returned": True}

    def finish_once(self, cycle_result):
        require(not self.spent, "AUTHORITY_RECEIPT_ALREADY_SPENT")
        self.spent = True
        if cycle_result.get("state") != "TERMINAL_EVIDENCE_BOUND_ORIGINALS_HELD":
            return {"state": "UNKNOWN_NO_RETRY", "stage": "cycle", "evidence": None, "release": None}

        stage = "evidence"
        try:
            self.evidence = self.publish(EVIDENCE_LEAF, cycle_result)
            self.check_tail()
            stage = "session_release"
            self.session_holder.close()
            require(not self.api.budget.retained and self.api.budget.live_handles == 1
                    and not self.receipt_parent.closed, "AUTHORITY_RECEIPT_RELEASE_UNCONFIRMED")
            stage = "release_receipt"
            self.release = self.publish(RELEASE_LEAF, {
                "schema": "g2-authority-custody-release/1",
                "state": "SESSION_ORIGINALS_RELEASED_RECEIPT_PARENT_HELD",
                "terminal_evidence": self.evidence,
                "session_holder_closed": True,
                "receipt_parent_identity": self.directory_ref["identity"],
                "counter_before_release_record": self.api.budget.snapshot(),
            })
            stage = "receipt_parent_release"
            self.check_tail()
            self.receipt_parent.close(tail=True)
            require(self.api.budget.live_handles == 0 and not self.api.budget.retained,
                    "AUTHORITY_RECEIPT_FINAL_CLOSE_UNCONFIRMED")
        except Exception as error:
            return {"state": "UNKNOWN_NO_RETRY", "stage": stage, "issue_type": type(error).__name__[:48],
                    "evidence": self.evidence, "release": self.release}
        return {"state": "RECEIPTS_WRITTEN_AND_LOCAL_HANDLES_RELEASED",
                "evidence": self.evidence, "release": self.release}
