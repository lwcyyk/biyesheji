"""Publish exact, independently authorized pre-Commit documents using continuous custody."""

from hashlib import sha256
import json
from pathlib import Path
import re


BASE = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
DIRECTORY = re.compile(r"G2_NATIVE_FORMAL_ATTEMPT_[0-9]{1,6}")
PRECOMMIT = (("manifest.json", 32768), ("execution_plan.json", 32768), ("issuer_commit.json", 8192))
RESOURCE_KEYS = {f"R{index}" for index in range(1, 9)}


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def is_digest(value):
    return type(value) is str and len(value) == 64 and all(char in "0123456789abcdef" for char in value)


def unique_fields(items):
    value = dict(items)
    require(len(value) == len(items), "PRECOMMIT_PUBLISH_DUPLICATE_MEMBER")
    return value


def approved_base(body, accepted_digest):
    require(type(body) is bytes and 0 < len(body) <= 131072 and is_digest(accepted_digest)
            and sha256(body).hexdigest() == accepted_digest, "PRECOMMIT_PUBLISH_APPROVED_BASE_BYTES")
    plan = json.loads(body, object_pairs_hook=unique_fields)
    require(type(plan) is dict and plan.get("scope") == "native-formal-positive-v693"
            and plan.get("dispatch_enabled") is True and type(plan.get("formal_native_starts")) is int
            and plan["formal_native_starts"] == 0 and type(plan.get("formal_native_remaining")) is int
            and plan["formal_native_remaining"] == 1, "PRECOMMIT_PUBLISH_FORMAL_SCOPE")
    resources = plan.get("formal_approved_resources")
    contract = plan.get("issuer_formal_contract")
    require(type(resources) is dict and resources.keys() == RESOURCE_KEYS and all(v is not None for v in resources.values())
            and type(contract) is dict and contract.get("state") == "APPROVED"
            and contract.get("formal_resources_approved") is True
            and type(contract.get("formal_P_creates_allowed")) is int and contract["formal_P_creates_allowed"] == 1,
            "PRECOMMIT_PUBLISH_RESOURCES_REQUIRED")
    return plan


class AuthorizedDocumentHandoff:
    """An admitted publisher's one-shot transfer from exact bytes to held original leases.

    verify_admitted_base and verify_document_approval authenticate independent decisions.
    Neither callback is replaced by a flag in a proposed document. The outer owns
    the publisher, parent, token and every FileWriteHandoff through terminal disposition.
    """

    def __init__(self, sdk, api, *, directory_original, directory_reference, ordinary, handoff_type,
                 verify_publisher, verify_admitted_base, verify_document_approval, receive_authorized_body,
                 exact_plan, exact_plan_digest):
        formal = approved_base(exact_plan, exact_plan_digest)
        require(type(formal.get("run_directory")) is str, "PRECOMMIT_PUBLISH_FIXED_DIRECTORY")
        path = Path(formal["run_directory"])
        require(path.parent == BASE and DIRECTORY.fullmatch(path.name) is not None,
                "PRECOMMIT_PUBLISH_FIXED_DIRECTORY")
        require(type(directory_reference) is dict and directory_reference.get("path") == str(path),
                "PRECOMMIT_PUBLISH_PARENT_REFERENCE")
        require(all(callable(cb) for cb in (verify_publisher, verify_admitted_base, verify_document_approval,
                                           receive_authorized_body, handoff_type)), "PRECOMMIT_PUBLISH_CALLBACKS")
        require(verify_admitted_base(exact_plan, exact_plan_digest) is True, "PRECOMMIT_PUBLISH_BASE_AUTHENTICATION")
        self.sdk, self.api = sdk, api
        self.directory, self.directory_original, self.ordinary = path, directory_original, ordinary
        self.directory_reference = directory_reference.copy()
        self.verify_publisher, self.verify_document_approval = verify_publisher, verify_document_approval
        self.receive_authorized_body, self.handoff_type = receive_authorized_body, handoff_type
        self.base_digest = exact_plan_digest
        self.descriptor = "O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)"
        self.handoffs = []
        self.index = 0
        self.unknown = False

    def verify_originals(self, deadline):
        require(type(deadline) is int and self.sdk.moment_ns() < deadline <= self.api.budget.work_until_ns,
                "PRECOMMIT_PUBLISH_DEADLINE")
        require(self.verify_publisher() is True and not self.directory_original.closed and not self.ordinary.closed,
                "PRECOMMIT_PUBLISH_ORIGINALS")
        facts = self.api.identity(self.directory_original, self.directory, directory=True)
        desc = self.api.descriptor(self.directory_original)
        mask = self.api.allowed_mask(desc["raw"], self.ordinary)
        ref = self.directory_reference
        require(facts["identity"] == ref["identity"] and desc["protected"] and desc["owner"] == "S-1-5-32-544"
                and desc["sha256"] == ref["descriptor_sha256"] and mask == ref["ordinary_maximum"]
                and not mask & 0xD0156, "PRECOMMIT_PUBLISH_DIRECTORY_ORIGINAL")

    def __call__(self, leaf, request_sha256, deadline):
        require(not self.unknown and self.index < len(PRECOMMIT), "PRECOMMIT_PUBLISH_ALREADY_SPENT")
        self.unknown = True
        expected, width = PRECOMMIT[self.index]
        require(leaf == expected and is_digest(request_sha256), "PRECOMMIT_PUBLISH_REQUEST_SCOPE")
        self.verify_originals(deadline)
        offered = self.receive_authorized_body(leaf, request_sha256, deadline)
        require(type(offered) is dict and set(offered) == {"body", "decision", "binding"},
                "PRECOMMIT_PUBLISH_AUTHORIZATION_SCOPE")
        body = offered["body"]
        require(type(body) is bytes and 0 < len(body) <= width, "PRECOMMIT_PUBLISH_BODY_WIDTH")
        binding = {"leaf": leaf, "request_sha256": request_sha256, "approved_base_sha256": self.base_digest,
                   "bytes": len(body), "sha256": sha256(body).hexdigest()}
        require(type(offered["binding"]) is dict and type(offered["binding"].get("bytes")) is int
                and offered["binding"] == binding and self.verify_document_approval(binding,
                offered["decision"], deadline) is True, "PRECOMMIT_PUBLISH_DECISION_BINDING")
        self.verify_originals(deadline)
        path = self.directory / leaf
        writer = self.handoff_type(self.sdk, self.api, path, self.descriptor)
        self.handoffs.append(writer)
        lease, reference = writer.publish(body, deadline)
        require(writer.state == "READ_COMPATIBLE_ORIGINAL_HELD" and writer.lease is lease and not lease.closed
                and reference["path"] == str(path) and reference["bytes"] == len(body)
                and reference["sha256"] == binding["sha256"], "PRECOMMIT_PUBLISH_READ_LEASE")
        self.verify_originals(deadline)
        self.index += 1
        self.unknown = False
        return {"lease": lease, "reference": reference.copy(), "request_sha256": request_sha256}
