"""Create one plan and transfer file custody to a read-compatible lease."""

from hashlib import sha256
from pathlib import Path
import re


CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
PLAN_LEAF = re.compile(r"g2_native_manager_plan_[0-9a-f]{32}\.json")
PLAN_CAP = 131072
WRITE_CHUNK = 8192
READ_ACCESS = 0x80020080
WRITE_ACCESS = 0xC0020080
SHARE_READ = 1
SHARE_READ_WRITE = 3


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


class FileWriteHandoff:
    """Keep the file object held through the change in sharing mode.

    The controller retains this object on any exception. Only the writer and
    bridge closes issued on the successful path happen here. A failed close
    stays with outer custody, and neither creation nor closes are replayed.
    """

    def __init__(self, sdk, api, path, descriptor):
        self.sdk, self.api, self.path, self.descriptor = sdk, api, Path(path), descriptor
        self.state = "CREATED"
        self.writer = self.bridge = self.lease = None

    def verify_deadline(self, deadline):
        require(type(deadline) is int and self.sdk.moment_ns() < deadline <= self.api.budget.work_until_ns,
                "PLAN_PUBLICATION_DEADLINE")

    def publish(self, body, deadline):
        require(self.state == "CREATED", "PLAN_PUBLICATION_ALREADY_SPENT")
        require(type(body) is bytes and 0 < len(body) <= PLAN_CAP, "PLAN_PUBLICATION_BODY_WIDTH")
        self.state = "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY"
        self.verify_deadline(deadline)
        api = self.api
        self.writer = api.open(self.path, WRITE_ACCESS, share=SHARE_READ, create=True, sddl=self.descriptor)
        created = api.identity(self.writer, self.path, require_unique_link=True)
        require(created["bytes"] == 0 and not created["directory"], "PLAN_PUBLICATION_CREATE_NEW")
        for offset in range(0, len(body), WRITE_CHUNK):
            api.write(self.writer, body[offset:offset + WRITE_CHUNK])
        api.flush(self.writer)
        finished = {**created, "bytes": len(body)}
        api.source_end_identity(self.writer, finished)

        self.verify_deadline(deadline)
        self.bridge = api.open(self.path, READ_ACCESS, share=SHARE_READ_WRITE)
        require(api.identity(self.bridge, self.path, require_unique_link=True) == finished,
                "PLAN_PUBLICATION_BRIDGE_OBJECT")
        self.writer.close()

        self.lease = api.open(self.path, READ_ACCESS, share=SHARE_READ)
        require(api.identity(self.lease, self.path, require_unique_link=True) == finished,
                "PLAN_PUBLICATION_LEASE_OBJECT")
        self.bridge.close()
        self.verify_deadline(deadline)
        self.state = "READ_COMPATIBLE_ORIGINAL_HELD"
        return self.lease, {"path": str(self.path), "identity": finished["identity"],
                            "bytes": len(body), "sha256": sha256(body).hexdigest()}


class ProtectedPlanPublisher:
    """The publish_plan callback expected by V733 staged activation."""

    def __init__(self, sdk, api, path, *, held_parent, parent_reference, ordinary_token):
        path = Path(path)
        require(path.parent == CODE and PLAN_LEAF.fullmatch(path.name) is not None, "PLAN_PUBLICATION_FIXED_TARGET")
        require(type(parent_reference) is dict and parent_reference.get("path") == str(CODE),
                "PLAN_PUBLICATION_PARENT_REFERENCE")
        self.held_parent, self.ordinary = held_parent, ordinary_token
        self.parent_reference = parent_reference.copy()
        descriptor = "O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FRFX;;;" + sdk.OWNER_SID + ")"
        self.handoff = FileWriteHandoff(sdk, api, path, descriptor)
        self.state = "CREATED"

    def verify_parent(self):
        api = self.handoff.api
        reference = self.parent_reference
        require(not self.held_parent.closed and not self.ordinary.closed, "PLAN_PUBLICATION_PARENT_OR_TOKEN_CLOSED")
        facts = api.identity(self.held_parent, CODE, directory=True)
        descriptor = api.descriptor(self.held_parent)
        ordinary_mask = api.allowed_mask(descriptor["raw"], self.ordinary)
        require(facts["identity"] == reference["identity"] and descriptor["sha256"] == reference["descriptor_sha256"]
                and descriptor["owner"] == reference["owner"] == "S-1-5-32-544" and descriptor["protected"]
                and ordinary_mask == reference["ordinary_maximum"] and not ordinary_mask & 0xD0156,
                "PLAN_PUBLICATION_PARENT_CHANGED")

    def __call__(self, path, body, deadline):
        require(Path(path) == self.handoff.path, "PLAN_PUBLICATION_TARGET_CHANGED")
        require(self.state == "CREATED", "PLAN_PUBLICATION_ALREADY_SPENT")
        self.state = "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY"
        self.handoff.verify_deadline(deadline)
        self.verify_parent()
        lease, reference = self.handoff.publish(body, deadline)
        self.verify_parent()
        self.handoff.verify_deadline(deadline)
        self.state = "V733_SAME_HANDLE_READBACK_REQUIRED"
        return lease, reference
