"""Deliver already-issued pre-Commit references over a dedicated qualified channel."""

from hashlib import sha256
import json
from pathlib import Path


STEPS = (
    ("offer_manifest", "manifest.json", ()),
    ("offer_execution_plan", "execution_plan.json", ("manifest", "issuer_birth_receipt")),
    ("offer_issuer_commit", "issuer_commit.json", ("manifest", "issuer_birth_receipt", "execution_plan")),
)
REFERENCES = {
    "manifest": ("manifest.json", 32768),
    "issuer_birth_receipt": ("issuer_birth_receipt.json", 8192),
    "execution_plan": ("execution_plan.json", 32768),
    "issuer_commit": ("issuer_commit.json", 8192),
}
BY_LEAF = {leaf: (key, limit) for key, (leaf, limit) in REFERENCES.items()}
CONTEXT_KEYS = {role + suffix for role in ("issuer", "entry", "observer") for suffix in ("_pid", "_created")}


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def hex_field(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


def decimal_filetime(value):
    return (type(value) is str and 0 < len(value) <= 20 and value[0] != "0" and value.isascii()
            and value.isdecimal() and int(value) < 2**64)


def precommit_context(value):
    require(type(value) is dict and set(value) == CONTEXT_KEYS, "PRECOMMIT_ORIGINAL_CONTEXT")
    pids = [value[role + "_pid"] for role in ("issuer", "entry", "observer")]
    require(all(type(pid) is int and 0 < pid < 2**32 for pid in pids) and len(set(pids)) == 3
            and all(decimal_filetime(value[field]) for field in CONTEXT_KEYS if field.endswith("_created")),
            "PRECOMMIT_ORIGINAL_IDENTITY")
    return value.copy()


class PrecommitOrder:
    def __init__(self, channel, directory, context):
        require(channel.phase == "manifest_ref" and channel.sequence == 0, "PRECOMMIT_CHANNEL_ALREADY_USED")
        self.channel = channel
        self.directory = Path(directory)
        require(self.directory.is_absolute(), "PRECOMMIT_DIRECTORY")
        self.context = precommit_context(context)
        self.references = {}
        self.index = 0
        self.poisoned = False
        channel.phase = STEPS[0][0]

    def reference(self, ref, leaf):
        _, cap = BY_LEAF[leaf]
        require(type(ref) is dict and set(ref) == {"path", "identity", "bytes", "sha256"}
                and ref["path"] == str(self.directory / leaf) and type(ref["bytes"]) is int and 0 < ref["bytes"] <= cap
                and hex_field(ref["identity"], 48) and hex_field(ref["sha256"], 64), "PRECOMMIT_FILE_REFERENCE")
        return ref.copy()

    def request(self, leaf, value, expected_leaf, dependency_names):
        require(leaf == expected_leaf and type(value) is dict and set(value) == CONTEXT_KEYS | set(dependency_names),
                "PRECOMMIT_REQUEST_SCOPE")
        require({key: value[key] for key in CONTEXT_KEYS} == self.context, "PRECOMMIT_REQUEST_BIRTH")
        dependencies = {}
        for name in dependency_names:
            dep = self.reference(value[name], REFERENCES[name][0])
            require(name not in self.references or self.references[name] == dep, "PRECOMMIT_PRIOR_REFERENCE")
            dependencies[name] = dep
        require(len({ref["identity"] for ref in dependencies.values()}) == len(dependencies), "PRECOMMIT_DEPS_ALIAS")
        return self.context | dependencies

    def next(self):
        require(not self.poisoned and self.index < len(STEPS), "PRECOMMIT_SEQUENCE_SPENT")
        self.poisoned = True
        action, leaf, names = STEPS[self.index]
        next_action = STEPS[self.index + 1][0] if self.index + 1 < len(STEPS) else None
        return action, leaf, names, next_action

    def confirmed(self, leaf, checked, dependencies):
        identities = {ref["identity"] for ref in self.references.values()} | {ref["identity"] for ref in dependencies.values()}
        require(checked["identity"] not in identities, "PRECOMMIT_REFERENCE_ALIAS")
        self.references.update({name: ref.copy() for name, ref in dependencies.items()})
        self.references[BY_LEAF[leaf][0]] = checked.copy()
        self.index += 1
        self.poisoned = False


class PrecommitDocumentOffers(PrecommitOrder):
    """Callable for V722.offer. Failure spends the channel and never opens a document."""

    def __call__(self, leaf, value, deadline):
        action, expected, names, next_action = self.next()
        checked = self.request(leaf, value, expected, names)
        request = {"leaf": leaf, "context": checked}
        expected_hash = sha256(self.channel.sdk.canonical(request)).hexdigest()
        response = self.channel.exchange(action, next_action, request, deadline)
        require(type(response) is dict and set(response) == {"request_sha256", "reference"}
                and response["request_sha256"] == expected_hash, "PRECOMMIT_REPLY_REQUEST_MISMATCH")
        ref = self.reference(response["reference"], leaf)
        self.confirmed(leaf, ref, {name: checked[name] for name in names})
        return ref


class PrecommitReferenceResponder(PrecommitOrder):
    """Reply with a verified, already-issued reference from an independent publisher."""

    def __init__(self, channel, directory, context, *, verify_peer, lookup_issued):
        super().__init__(channel, directory, context)
        require(callable(verify_peer) and callable(lookup_issued), "PRECOMMIT_RESPONDER_INPUTS")
        self.verify_peer = verify_peer
        self.lookup_issued = lookup_issued

    def serve_next(self, deadline):
        action, leaf, names, next_action = self.next()
        channel = self.channel
        require(channel.phase == action and channel.sequence == self.index, "PRECOMMIT_RESPONDER_SEQUENCE")
        channel.phase = None
        channel.check_time(deadline)
        self.verify_peer()
        channel.polls_left = channel.maximum_polls
        channel.bytes_left = channel.maximum_request
        width = int.from_bytes(channel.read_exact(4, deadline), "little")
        require(0 < width <= channel.maximum_request - 4, "PRECOMMIT_WIRE_REQUEST_WIDTH")
        raw = channel.read_exact(width, deadline)
        frame = json.loads(raw)
        require(type(frame) is dict and set(frame) == {"action", "sequence", "value"} and frame["action"] == action
                and type(frame["sequence"]) is int and frame["sequence"] == self.index + 1
                and channel.sdk.canonical(frame) == raw, "PRECOMMIT_WIRE_REQUEST")
        payload = frame["value"]
        require(type(payload) is dict and set(payload) == {"leaf", "context"}, "PRECOMMIT_WIRE_VALUE")
        request = self.request(payload["leaf"], payload["context"], leaf, names)
        request_hash = sha256(channel.sdk.canonical(payload)).hexdigest()
        channel.check_time(deadline)
        self.verify_peer()
        offered = self.reference(self.lookup_issued(leaf, request, deadline), leaf)
        self.confirmed(leaf, offered, {name: request[name] for name in names})
        self.poisoned = True
        response = channel.sdk.bounded_canonical({"action": action, "sequence": self.index, "status": "CONFIRMED",
                    "value": {"request_sha256": request_hash, "reference": offered}},
                    min(channel.maximum_response, channel.sdk.MAX_RECORD - 4))
        channel.check_time(deadline)
        self.verify_peer()
        channel.api.write(channel.pipe, len(response).to_bytes(4, "little") + response)
        channel.check_time(deadline)
        channel.sequence = self.index
        channel.phase = next_action
        self.poisoned = False
