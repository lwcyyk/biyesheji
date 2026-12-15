"""Read a single Commit witness from the independently bound issuer pipe."""

import ctypes
from ctypes import wintypes
import json


MAX_WITNESS_BODY = 512


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def hex_field(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def unique_members(items):
    result = dict(items)
    require(len(result) == len(items), "COMMIT_WITNESS_DUPLICATE_MEMBER")
    return result


class _CommitWitnessReader:
    """Borrow a bounded reader and original process. No approval I/O occurs here."""

    def __init__(self, transport, commit_sha, verify_peer):
        require(hex_field(commit_sha) and transport.maximum_request >= MAX_WITNESS_BODY + 4,
                "COMMIT_WITNESS_INPUT")
        self.transport = transport
        self.commit_sha = commit_sha
        self.verify_peer = verify_peer
        self.spent = False

    def verify(self):
        reader = self.transport
        require(self.verify_peer(reader.api, reader.pipe, reader.authority, reader.birth, server_end=True)
                == reader.birth, "COMMIT_WITNESS_PEER")
        mode = wintypes.DWORD()
        reader.api.budget.charge("commit_witness_pipe_mode", read=4)
        reader.api.win(reader.pipe_state(reader.pipe.value, ctypes.byref(mode), None, None, None, None, 0),
                       "commit witness pipe mode")
        require(mode.value & 3 == 1, "COMMIT_WITNESS_BYTE_NOWAIT_REQUIRED")

    def observed_commit(self, deadline):
        require(not self.spent, "COMMIT_WITNESS_ALREADY_SPENT")
        self.spent = True
        reader = self.transport
        reader.check_time(deadline)
        self.verify()
        reader.polls_left = reader.maximum_polls
        reader.bytes_left = MAX_WITNESS_BODY + 4
        width = int.from_bytes(reader.read_exact(4, deadline), "little")
        require(0 < width <= MAX_WITNESS_BODY, "COMMIT_WITNESS_WIDTH")
        event = json.loads(reader.read_exact(width, deadline), object_pairs_hook=unique_members)
        require(type(event) is dict and set(event) == {"event", "commit_sha256", "challenge", "entry_resumes"}
                and event["event"] == "COMMIT_OBSERVED" and event["commit_sha256"] == self.commit_sha
                and hex_field(event["challenge"]) and type(event["entry_resumes"]) is int
                and event["entry_resumes"] == 0, "COMMIT_WITNESS_EVENT_BINDING")
        self.verify()
        reader.check_time(deadline)
        return event


class IndependentCommitWitness(_CommitWitnessReader):
    """Formal inputs must carry a qualified, Job-free original issuer identity."""

    def __init__(self, transport, commit_sha, verify_peer):
        birth = transport.birth
        require(type(birth) is dict and birth.get("in_job") is False and birth.get("exited") == 0
                and type(birth.get("pid")) is int and birth["pid"] > 0
                and type(birth.get("created")) is int and birth["created"] > 0,
                "COMMIT_WITNESS_QUALIFIED_ISSUER")
        super().__init__(transport, commit_sha, verify_peer)
