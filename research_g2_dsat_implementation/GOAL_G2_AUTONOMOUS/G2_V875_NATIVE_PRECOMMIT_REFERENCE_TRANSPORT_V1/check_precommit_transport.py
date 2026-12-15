"""Exercise the candidate with the frozen V645 framing over in-memory wires."""

from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace as Box

HERE = Path(__file__).resolve().parent
PATH = Path(r"D:\G2-CC02-FormalHostCode-V1\authority_reference_channel_v645.py")
DIGEST = "287b4cd319582076d7b7ec1bc166f31362602334b9a1f0698748d7912c317ebe"
CONTROL = HERE.parent / "G2_NATIVE_FORMAL_ATTEMPT_999999"
U64 = str(2**64 - 1)
CTX = {key: value for i, role in enumerate(("issuer", "entry", "observer"))
       for key, value in ((role + "_pid", 2**32 - 1 - i), (role + "_created", U64))}


def canonical(data):
    return json.dumps(data, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


def bounded(data, width):
    body = canonical(data)
    assert len(body) <= width
    return body


def frame(data):
    body = canonical(data)
    return len(body).to_bytes(4, "little") + body


def reference(leaf, length, fill):
    return {"path": str(CONTROL / leaf), "identity": fill * 48, "bytes": length, "sha256": fill * 64}


MANIFEST = reference("manifest.json", 32768, "a")
BIRTH = reference("issuer_birth_receipt.json", 8192, "b")
PLAN = reference("execution_plan.json", 32768, "c")
COMMIT = reference("issuer_commit.json", 8192, "d")
FROZEN = dict(zip(("manifest.json", "execution_plan.json", "issuer_commit.json"), (MANIFEST, PLAN, COMMIT), strict=True))


def refusal(fn, issue):
    try:
        fn()
    except ValueError as error:
        assert str(error) == issue, str(error)
    else:
        raise AssertionError(issue + " missing")


class Duplex:
    def __init__(self, channel_type, candidate, fault=None):
        self.fault = fault
        self.sizes = {"request": [], "response": []}
        self.buffers = {"request": b"", "response": b""}
        self.lookup_calls = []
        self.client_verifications = 0
        self.server_verifications = 0
        sdk = Box(canonical=canonical, bounded_canonical=bounded, wire=frame, MAX_RECORD=32768)
        self.client = object.__new__(channel_type)
        vars(self.client).update(sdk=sdk, api=Box(write=self.request), pipe=object(), phase="manifest_ref", sequence=0,
                                 check_time=self.check_time, verify_endpoint=self.verify_client,
                                 read_exact=lambda n, _: self.read("response", n), maximum_request=4096,
                                 maximum_response=4096, maximum_polls=32)
        self.server = Box(sdk=sdk, api=Box(write=self.reply), pipe=object(), phase="manifest_ref", sequence=0,
                          check_time=self.check_time, read_exact=lambda n, _: self.read("request", n),
                          maximum_request=4096, maximum_response=4096, maximum_polls=32)
        self.accept = candidate["PrecommitReferenceResponder"](self.server, CONTROL, CTX, verify_peer=self.verify_server,
                                                                lookup_issued=self.lookup)
        self.offer = candidate["PrecommitDocumentOffers"](self.client, CONTROL, CTX)

    def check_time(self, time):
        assert time == 99

    def verify_client(self):
        self.client_verifications += 1

    def verify_server(self):
        self.server_verifications += 1

    def read(self, lane, width):
        body = self.buffers[lane]
        assert len(body) >= width
        self.buffers[lane] = body[width:]
        return body[:width]

    def lookup(self, leaf, request, time):
        assert time == 99 and {key: request[key] for key in CTX} == CTX
        self.lookup_calls.append(leaf)
        return FROZEN[leaf]

    def request(self, _, body):
        self.sizes["request"].append(len(body))
        self.buffers["request"] = body
        self.accept.serve_next(99)

    def reply(self, _, body):
        self.sizes["response"].append(len(body))
        if self.fault == "old_request":
            value = json.loads(body[4:])
            value["value"]["request_sha256"] = "0" * 64
            body = frame(value)
        self.buffers["response"] = body


def main():
    candidate = HERE / "precommit_reference_transport.py"
    body = candidate.read_bytes()
    assert sha256(body).hexdigest() == "0ffb9df777c9eca438cdd27c63456125995c7962420b4e6e5afcc308dfd31f6e"
    definitions = {}
    exec(compile(body, str(candidate), "exec", dont_inherit=True), definitions)
    raw = PATH.read_bytes()
    assert sha256(raw).hexdigest() == DIGEST
    reference_code = {}
    exec(compile(raw, str(PATH), "exec", dont_inherit=True), reference_code)
    source = reference_code["AuthorityReferenceChannel"]
    good = Duplex(source, definitions)
    assert good.offer("manifest.json", CTX, 99) == MANIFEST
    context = CTX | {"manifest": MANIFEST, "issuer_birth_receipt": BIRTH}
    assert good.offer("execution_plan.json", context, 99) == PLAN
    assert good.offer("issuer_commit.json", context | {"execution_plan": PLAN}, 99) == COMMIT
    assert good.client_verifications == 6 and good.server_verifications == 9
    assert not good.buffers["request"] and not good.buffers["response"]
    assert good.client.sequence == good.server.sequence == 3 and good.client.phase is good.server.phase is None
    refusal(lambda: good.offer("issuer_commit.json", context, 99), "PRECOMMIT_SEQUENCE_SPENT")

    stale = Duplex(source, definitions, "old_request")
    refusal(lambda: stale.offer("manifest.json", CTX, 99), "PRECOMMIT_REPLY_REQUEST_MISMATCH")
    refusal(lambda: stale.offer("manifest.json", CTX, 99), "PRECOMMIT_SEQUENCE_SPENT")
    assert stale.lookup_calls == ["manifest.json"] and len(stale.sizes["request"]) == 1

    changed = Duplex(source, definitions)
    changed.offer("manifest.json", CTX, 99)
    changed.offer("execution_plan.json", context, 99)
    next_context = context | {"execution_plan": PLAN, "issuer_birth_receipt": BIRTH | {"identity": "e" * 48}}
    refusal(lambda: changed.offer("issuer_commit.json", next_context, 99), "PRECOMMIT_PRIOR_REFERENCE")
    assert len(changed.sizes["request"]) == 2

    rejected = Duplex(source, definitions)
    refusal(lambda: rejected.offer("execution_plan.json", context, 99), "PRECOMMIT_REQUEST_SCOPE")
    assert not rejected.sizes["request"]

    proof = {"schema": "g2-v875-precommit-reference-transport/1", "state": "PASS_MODEL_PRECOMMIT_REFERENCE_AND_REQUEST_BINDING",
             "protected_V645": {"path": str(PATH), "bytes": len(raw), "sha256": DIGEST},
             "candidate_sha256": sha256(candidate.read_bytes()).hexdigest(), "scope": "In-memory wire, no OS peer or file body reads.",
             "requests_with_prefix_bytes": good.sizes["request"], "responses_with_prefix_bytes": good.sizes["response"],
             "client_peer_verifications": good.client_verifications, "server_peer_verifications": good.server_verifications,
             "first_failure": {"stale_request_digest": "PRECOMMIT_REPLY_REQUEST_MISMATCH",
                               "replaced_birth_reference": "PRECOMMIT_PRIOR_REFERENCE",
                               "early_plan_request": "PRECOMMIT_REQUEST_SCOPE"},
             "protected_document_reads": 0, "documents_issued": 0, "formal_native_starts": 0}
    with (HERE / "precommit_transport.controls.actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(proof, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
