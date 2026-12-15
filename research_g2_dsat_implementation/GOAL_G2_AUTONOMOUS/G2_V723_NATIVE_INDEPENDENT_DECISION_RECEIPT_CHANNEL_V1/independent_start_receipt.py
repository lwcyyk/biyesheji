"""Receive an independently issued START reference over a bound authority channel."""

from hashlib import sha256
from pathlib import Path


ACTION = "independent_start_receipt"
ROLES = ("observer", "issuer", "entry")
REVIEW_FIELDS = {"commit_sha256", "post_commit_challenge", "entry_resumes"} | {
    role + ending for role in ROLES for ending in ("_pid", "_created")
}
APPROVAL_LEAF = "independent_start_approval.json"
APPROVAL_BYTES = 8192


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def hex_field(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


def pid_field(value):
    return type(value) is int and 0 < value <= 0xFFFFFFFF


def creation_field(value):
    return (type(value) is str and 0 < len(value) <= 20 and value[0] != "0"
            and value.isascii() and value.isdecimal() and int(value) <= 0xFFFFFFFFFFFFFFFF)


class IndependentStartReceipt:
    """Use a dedicated admitted channel to the independent decision owner."""

    def __init__(self, channel, control_directory, local_authority_pid):
        require(channel.phase == "manifest_ref" and channel.sequence == 0
                and pid_field(local_authority_pid) and pid_field(channel.birth.get("pid"))
                and channel.birth["pid"] != local_authority_pid,
                "START_RECEIPT_CHANNEL_SCOPE")
        self.channel = channel
        self.directory = Path(control_directory)
        require(self.directory.is_absolute(), "START_RECEIPT_CONTROL_DIRECTORY")
        self.authority_pid = local_authority_pid
        self.operator_pid = channel.birth["pid"]
        self.spent = False

    def __call__(self, review, deadline_ns):
        require(not self.spent, "START_RECEIPT_ALREADY_SPENT")
        self.spent = True
        require(type(review) is dict and set(review) == REVIEW_FIELDS
                and hex_field(review["commit_sha256"], 64)
                and hex_field(review["post_commit_challenge"], 64)
                and type(review["entry_resumes"]) is int and review["entry_resumes"] == 0
                and all(pid_field(review[role + "_pid"]) and creation_field(review[role + "_created"])
                        for role in ROLES), "START_RECEIPT_COMMIT_REVIEW")
        require(len({self.authority_pid, self.operator_pid, *(review[role + "_pid"] for role in ROLES)}) == 5,
                "START_RECEIPT_ROLE_ALIAS")
        require(type(deadline_ns) is int and 0 < deadline_ns <= 0xFFFFFFFFFFFFFFFF
                and self.channel.phase == "manifest_ref" and self.channel.sequence == 0,
                "START_RECEIPT_REQUEST_SCOPE")
        payload = {"review": review.copy(), "deadline_ns": str(deadline_ns),
                   "authority_pid": self.authority_pid, "decision_owner_pid": self.operator_pid}
        request_sha = sha256(self.channel.sdk.canonical(payload)).hexdigest()
        self.channel.phase = ACTION
        response = self.channel.exchange(ACTION, None, payload, deadline_ns)
        require(type(response) is dict and response.get("request_sha256") == request_sha,
                "START_RECEIPT_REQUEST_MISMATCH")
        require(response.get("decision") == "APPROVE", "START_RECEIPT_NOT_APPROVED")
        require(set(response) == {"request_sha256", "decision", "approval"},
                "START_RECEIPT_RESPONSE_SCOPE")
        approval = response["approval"]
        require(type(approval) is dict and set(approval) == {"path", "identity", "bytes", "sha256"}
                and approval["path"] == str(self.directory / APPROVAL_LEAF)
                and hex_field(approval["identity"], 48) and hex_field(approval["sha256"], 64)
                and type(approval["bytes"]) is int and 0 < approval["bytes"] <= APPROVAL_BYTES,
                "START_RECEIPT_FILE_REFERENCE")
        return approval.copy()
