"""Exchange an independently issued START reference over a bound authority channel."""

import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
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


def validate_review(review, authority_pid, operator_pid):
    require(type(review) is dict and set(review) == REVIEW_FIELDS
            and hex_field(review["commit_sha256"], 64)
            and hex_field(review["post_commit_challenge"], 64)
            and type(review["entry_resumes"]) is int and review["entry_resumes"] == 0
            and all(pid_field(review[role + "_pid"]) and creation_field(review[role + "_created"])
                    for role in ROLES), "START_RECEIPT_COMMIT_REVIEW")
    require(len({authority_pid, operator_pid, *(review[role + "_pid"] for role in ROLES)}) == 5,
            "START_RECEIPT_ROLE_ALIAS")


def validate_approval(approval, directory):
    require(type(approval) is dict and set(approval) == {"path", "identity", "bytes", "sha256"}
            and approval["path"] == str(directory / APPROVAL_LEAF)
            and hex_field(approval["identity"], 48) and hex_field(approval["sha256"], 64)
            and type(approval["bytes"]) is int and 0 < approval["bytes"] <= APPROVAL_BYTES,
            "START_RECEIPT_FILE_REFERENCE")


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
        validate_review(review, self.authority_pid, self.operator_pid)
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
        validate_approval(approval, self.directory)
        return approval.copy()



class IndependentStartResponder:
    """Serve a single independent decision using the caller's admitted peer."""

    def __init__(self, channel, control_directory, owner_birth, verify_peer, decide):
        require(channel.phase == "manifest_ref" and channel.sequence == 0
                and pid_field(owner_birth.get("pid")) and pid_field(channel.birth.get("pid"))
                and owner_birth["pid"] != channel.birth["pid"] and channel.birth.get("in_job") is False
                and callable(verify_peer) and callable(decide), "START_RESPONDER_CHANNEL_SCOPE")
        self.channel = channel
        self.directory = Path(control_directory)
        require(self.directory.is_absolute(), "START_RESPONDER_CONTROL_DIRECTORY")
        self.owner_birth = owner_birth.copy()
        self.verify_peer = verify_peer
        self.decide = decide
        self.spent = False

    def verify_source(self):
        channel = self.channel
        require(self.verify_peer(channel.api, channel.pipe, channel.authority, channel.birth, server_end=True)
                == channel.birth, "START_RESPONDER_AUTHORITY_ORIGINAL")
        mode = wintypes.DWORD()
        channel.api.budget.charge("start_responder_pipe_mode", read=4)
        channel.api.win(channel.pipe_state(channel.pipe.value, ctypes.byref(mode), None, None, None, None, 0),
                        "start responder mode")
        require(mode.value & 3 == 1, "START_RESPONDER_BYTE_NOWAIT_REQUIRED")

    def serve_once(self, latest_deadline_ns):
        require(not self.spent, "START_RESPONDER_ALREADY_SPENT")
        self.spent = True
        channel = self.channel
        require(channel.phase == "manifest_ref" and channel.sequence == 0,
                "START_RESPONDER_UNSPENT_TRANSPORT_REQUIRED")
        channel.phase = None
        channel.check_time(latest_deadline_ns)
        owner = channel.sdk.verified_admin(channel.api, job_free=True)["process"]
        require(owner == self.owner_birth, "START_RESPONDER_OWNER_ORIGINAL")
        self.verify_source()
        channel.polls_left = channel.maximum_polls
        channel.bytes_left = channel.maximum_request
        width = int.from_bytes(channel.read_exact(4, latest_deadline_ns), "little")
        require(0 < width <= channel.maximum_request - 4, "START_RESPONDER_REQUEST_WIDTH")
        raw = channel.read_exact(width, latest_deadline_ns)
        envelope = json.loads(raw)
        require(type(envelope) is dict and set(envelope) == {"action", "sequence", "value"}
                and envelope["action"] == ACTION and type(envelope["sequence"]) is int
                and envelope["sequence"] == 1 and channel.sdk.canonical(envelope) == raw,
                "START_RESPONDER_REQUEST_FRAME")
        request = envelope["value"]
        require(type(request) is dict
                and set(request) == {"review", "deadline_ns", "authority_pid", "decision_owner_pid"}
                and type(request["authority_pid"]) is int and request["authority_pid"] == channel.birth["pid"]
                and type(request["decision_owner_pid"]) is int and request["decision_owner_pid"] == owner["pid"]
                and creation_field(request["deadline_ns"]), "START_RESPONDER_REQUEST_BINDING")
        deadline = int(request["deadline_ns"])
        require(deadline <= latest_deadline_ns, "START_RESPONDER_DEADLINE_EXCEEDS_WINDOW")
        validate_review(request["review"], channel.birth["pid"], owner["pid"])
        channel.check_time(deadline)
        self.verify_source()
        request_sha = sha256(channel.sdk.canonical(request)).hexdigest()
        decision = self.decide(request["review"].copy(), request_sha, deadline)
        channel.check_time(deadline)
        require(type(decision) is dict and decision.get("decision") in ("APPROVE", "DENY"),
                "START_RESPONDER_DECISION_UNAVAILABLE")
        if decision["decision"] == "APPROVE":
            require(set(decision) == {"decision", "approval"}, "START_RESPONDER_DECISION_SCOPE")
            validate_approval(decision["approval"], self.directory)
        else:
            require(set(decision) == {"decision"}, "START_RESPONDER_DECISION_SCOPE")
        self.verify_source()
        response = channel.sdk.bounded_canonical({
            "sequence": 1, "action": ACTION, "status": "CONFIRMED",
            "value": {**decision, "request_sha256": request_sha},
        }, min(channel.maximum_response, channel.sdk.MAX_RECORD - 4))
        channel.check_time(deadline)
        channel.api.write(channel.pipe, len(response).to_bytes(4, "little") + response)
        channel.sequence = 1
        channel.check_time(deadline)
        return {"state": "INDEPENDENT_DECISION_REPLY_SENT", "decision": decision["decision"],
                "request_sha256": request_sha}
