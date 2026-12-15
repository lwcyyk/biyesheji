"""Serve already-issued Native references on a qualified original observer channel."""

import ctypes
from ctypes import wintypes
import json
from pathlib import Path


def require(value, issue):
    if not value:
        raise ValueError(issue)


def hex_field(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


class AuthorityReferenceServer:
    """The caller owns the qualified original observer, pipe and publisher.

    transport is the V645 bounded byte reader over the server end and original
    observer. records supplies independently verified, already-issued references.
    Its observed_commit method supplies an independent native event, never the
    event forwarded by this client.
    """

    def __init__(self, transport, records, directory, issuer_birth, entry_birth):
        self.transport = transport
        self.records = records
        self.directory = Path(directory)
        self.issuer_birth, self.entry_birth = issuer_birth.copy(), entry_birth.copy()
        self.phase = "manifest_ref"
        self.sequence = 0
        self.manifest = None
        self.commit = None

    def verify_observer(self):
        transport = self.transport
        api = transport.api
        peer = wintypes.DWORD()
        api.budget.charge("reference_channel_client_pid", read=4)
        api.win(api.GetNamedPipeClientProcessId(transport.pipe.value, ctypes.byref(peer)), "reference observer peer")
        api.budget.charge("reference_channel_original_observer_pid", read=4)
        require(peer.value == transport.birth["pid"] == api.GetProcessId(transport.authority.value),
                "REFERENCE_SERVER_ORIGINAL_OBSERVER_PID")
        actual = api.fingerprint(transport.authority, expected_pid=peer.value)
        require(actual["created"] == transport.birth["created"] and not actual["exited"] and not actual["in_job"]
                and Path(actual["image"]) == Path(transport.birth["image"]), "REFERENCE_SERVER_ORIGINAL_OBSERVER_LIVE")
        mode = wintypes.DWORD()
        api.budget.charge("reference_server_byte_nowait", read=4)
        api.win(transport.pipe_state(transport.pipe.value, ctypes.byref(mode), None, None, None, None, 0),
                "reference server pipe mode")
        require(mode.value & 3 == 1, "REFERENCE_SERVER_BYTE_NOWAIT_REQUIRED")

    def validate_reference(self, record, leaf, maximum):
        require(type(record) is dict and record.get("path") == str(self.directory / leaf)
                and hex_field(record.get("identity"), 48) and hex_field(record.get("sha256"), 64)
                and type(record.get("bytes")) is int and 0 < record["bytes"] <= maximum,
                "REFERENCE_SERVER_BOUND_DOCUMENT:" + leaf)
        return {name: record[name] for name in ("path", "identity", "bytes", "sha256")}

    def manifest_response(self, request, deadline):
        require(request.get("issuer") == self.issuer_birth and request.get("entry") == self.entry_birth,
                "REFERENCE_SERVER_ORIGINAL_BIRTHS")
        offered = self.records.manifest_ref(deadline)
        self.manifest = self.validate_reference(offered, "manifest.json", 32768)
        return {"manifest": self.manifest}, "commit_refs"

    def commit_response(self, request, deadline):
        require(self.manifest is not None and request.get("manifest") == self.manifest,
                "REFERENCE_SERVER_MANIFEST_JOIN")
        birth = self.validate_reference(request.get("birth_receipt"), "issuer_birth_receipt.json", 8192)
        plan, commit = self.records.commit_refs(self.manifest, birth, deadline)
        plan = self.validate_reference(plan, "execution_plan.json", 32768)
        self.commit = self.validate_reference(commit, "issuer_commit.json", 8192)
        require(len({row["identity"] for row in (self.manifest, birth, plan, self.commit)}) == 4,
                "REFERENCE_SERVER_COMMIT_BUNDLE_ALIAS")
        return {"plan": plan, "commit": self.commit}, "start_decision"

    def start_response(self, request, deadline):
        observed = self.records.observed_commit(deadline)
        require(type(observed) is dict and observed == request.get("observed_commit")
                and observed.get("event") == "COMMIT_OBSERVED" and type(observed.get("entry_resumes")) is int
                and observed["entry_resumes"] == 0 and hex_field(observed.get("challenge"), 64)
                and self.commit is not None and observed.get("commit_sha256") == self.commit["sha256"],
                "REFERENCE_SERVER_INDEPENDENT_COMMIT_REQUIRED")
        approval, body = self.records.start_decision(observed, deadline)
        approval = self.validate_reference(approval, "independent_start_approval.json", 8192)
        require(approval["identity"] != self.commit["identity"] and type(body) is dict
                and body.get("schema") == "g2-live-issuer-independent-start/1" and body.get("decision") == "APPROVE"
                and body.get("post_commit_challenge") == observed["challenge"]
                and body.get("commit_sha256") == observed["commit_sha256"], "REFERENCE_SERVER_INDEPENDENT_DECISION")
        binding = {"schema": "g2-protected-start-reference/1", "sha256": approval["sha256"]}
        return {"approval": approval, "body": binding}, None

    def serve_next(self, deadline):
        handlers = {"manifest_ref": self.manifest_response, "commit_refs": self.commit_response,
                    "start_decision": self.start_response}
        action = self.phase
        require(action in handlers, "REFERENCE_SERVER_PHASE_ALREADY_SPENT")
        self.phase = None
        transport = self.transport
        transport.check_time(deadline)
        self.verify_observer()
        transport.polls_left = transport.maximum_polls
        transport.bytes_left = transport.maximum_request
        size = int.from_bytes(transport.read_exact(4, deadline), "little")
        require(0 < size <= transport.maximum_request - 4, "REFERENCE_SERVER_REQUEST_WIDTH")
        raw = transport.read_exact(size, deadline)
        message = json.loads(raw)
        require(type(message) is dict and transport.sdk.canonical(message) == raw and message.get("action") == action
                and type(message.get("sequence")) is int and message["sequence"] == self.sequence + 1
                and type(message.get("value")) is dict, "REFERENCE_SERVER_REQUEST_ORDER")
        transport.check_time(deadline)
        self.verify_observer()
        value, next_phase = handlers[action](message["value"], deadline)
        response = transport.sdk.bounded_canonical({
            "sequence": message["sequence"], "action": action, "status": "CONFIRMED", "value": value,
        }, transport.maximum_response)
        frame = len(response).to_bytes(4, "little") + response
        transport.check_time(deadline)
        self.verify_observer()
        for offset in range(0, len(frame), transport.sdk.MAX_RECORD):
            transport.check_time(deadline)
            transport.api.write(transport.pipe, frame[offset:offset + transport.sdk.MAX_RECORD])
        transport.check_time(deadline)
        self.sequence += 1
        self.phase = next_phase
