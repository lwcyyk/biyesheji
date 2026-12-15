"""Release one protected plan to the original manager after authority readiness."""

from hashlib import sha256
from pathlib import Path


CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
LISTENERS = {"control", "observer", "witness"}
READ_CHUNK = 16384


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def lowercase_hex(value, width):
    return (type(value) is str and len(value) == width
            and all(char in "0123456789abcdef" for char in value))


class StagedManagerActivation:
    """The caller supplies authenticated transport and retains every original.

    The authority-ready reader must bind its frame to both original processes.
    The publisher returns a read-only source lease at offset zero. The activation
    transport is already bound to the original manager and returns its ACK.
    """

    def __init__(self, sdk, api, registration, late_plan, *, manager, manager_birth,
                 authority, authority_birth, console, ordinary, endpoints,
                 plan_path, deadline_ns):
        require(registration.live_shape(manager_birth) and registration.live_shape(authority_birth)
                and not manager_birth["in_job"] and not authority_birth["in_job"]
                and manager_birth["pid"] != authority_birth["pid"], "ACTIVATION_LIVE_BIRTHS")
        require(type(deadline_ns) is int and sdk.moment_ns() < deadline_ns <= api.budget.work_until_ns,
                "ACTIVATION_DEADLINE")
        require(type(endpoints) is dict and set(endpoints) == LISTENERS
                and registration.valid_endpoint(endpoints["control"])
                and registration.valid_endpoint(endpoints["observer"])
                and registration.valid_witness_endpoint(endpoints["witness"])
                and len(set(endpoints.values())) == len(LISTENERS), "ACTIVATION_ENDPOINTS")
        plan_path = Path(plan_path)
        require(plan_path.parent == CODE and plan_path.suffix == ".json", "ACTIVATION_PLAN_PATH")
        self.sdk, self.api, self.registration, self.late_plan = sdk, api, registration, late_plan
        self.manager, self.authority, self.ordinary = manager, authority, ordinary
        self.manager_birth, self.authority_birth = manager_birth.copy(), authority_birth.copy()
        self.console, self.endpoints = console.copy(), endpoints.copy()
        self.plan_path, self.deadline_ns = plan_path, deadline_ns
        self.state = "CREATED"
        self.activation_issued = False
        self.plan_original = None

    def verify_live(self):
        require(self.sdk.moment_ns() < self.deadline_ns, "ACTIVATION_DEADLINE")
        handles = (self.manager, self.authority)
        require(all(not handle.closed and type(handle.value) is int and handle.value > 0 for handle in handles)
                and self.manager.value != self.authority.value, "ACTIVATION_ORIGINAL_HANDLES")
        require(not any(self.api.wait(handle, 0) for handle in handles), "ACTIVATION_ORIGINAL_EXITED")

    def verify_readiness(self, receipt):
        require(type(receipt) is dict and set(receipt) == {"manager_birth", "authority_birth", "endpoints", "listener_acl"}
                and self.registration.live_shape(receipt["manager_birth"])
                and self.registration.live_shape(receipt["authority_birth"])
                and receipt["manager_birth"] == self.manager_birth
                and receipt["authority_birth"] == self.authority_birth
                and receipt["endpoints"] == self.endpoints, "ACTIVATION_AUTHORITY_READY_BINDING")
        acl = receipt["listener_acl"]
        require(type(acl) is dict and set(acl) == LISTENERS, "ACTIVATION_AUTHORITY_LISTENER_SET")
        for facts in acl.values():
            require(type(facts) is dict and set(facts) == {"descriptor_sha256", "ordinary_maximum"}
                    and lowercase_hex(facts["descriptor_sha256"], 64)
                    and type(facts["ordinary_maximum"]) is int and 0 <= facts["ordinary_maximum"] <= 0xffffffff
                    and not facts["ordinary_maximum"] & 0xD0007, "ACTIVATION_AUTHORITY_LISTENER_ACCESS")

    def verify_published_plan(self, reference, size, digest):
        require(type(reference) is dict and set(reference) == {"path", "identity", "bytes", "sha256"}
                and reference["path"] == str(self.plan_path) and lowercase_hex(reference["identity"], 48)
                and type(reference["bytes"]) is int and reference["bytes"] == size
                and reference["sha256"] == digest, "ACTIVATION_PUBLISHED_PLAN_REFERENCE")
        original = self.plan_original
        require(not original.closed and not self.ordinary.closed, "ACTIVATION_PLAN_ORIGINAL_CLOSED")
        before = self.api.identity(original, self.plan_path, require_unique_link=True)
        require(before["identity"] == reference["identity"] and before["bytes"] == size,
                "ACTIVATION_PLAN_ORIGINAL_DIFFERENT")
        descriptor = self.api.descriptor(original)
        ordinary_mask = self.api.allowed_mask(descriptor["raw"], self.ordinary)
        require(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"]
                and not ordinary_mask & 0xD0156, "ACTIVATION_PLAN_PROTECTION")
        sha = sha256()
        for offset in range(0, size, READ_CHUNK):
            width = min(READ_CHUNK, size - offset)
            block = self.api.read(original, width)
            require(type(block) is bytes and len(block) == width, "ACTIVATION_PLAN_SHORT_READ")
            sha.update(block)
            del block
        require(self.api.read(original, 1) == b"" and sha.hexdigest() == digest,
                "ACTIVATION_PLAN_CONTENT_OR_EOF")
        self.api.source_end_identity(original, before)

    def activate_once(self, approved_bytes, approved_sha256, *, read_ready, publish_plan, send_activation):
        require(self.state == "CREATED", "ACTIVATION_ALREADY_SPENT")
        self.state = "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY"
        stage = "originals"
        try:
            self.verify_live()
            self.registration.verify_original(self.api, self.manager, self.manager_birth)
            stage = "authority_ready"
            receipt = read_ready(self.manager, self.authority, self.deadline_ns)
            self.verify_readiness(receipt)
            stage = "late_binding"
            self.verify_live()
            bound = self.late_plan.bind_manager_plan(
                self.sdk, self.api, self.registration, approved_bytes, approved_sha256,
                self.authority, self.authority_birth, self.endpoints, self.console,
            )
            size, digest = len(bound), sha256(bound).hexdigest()
            stage = "publication"
            require(self.sdk.moment_ns() < self.deadline_ns, "ACTIVATION_DEADLINE")
            self.plan_original, reference = publish_plan(self.plan_path, bound, self.deadline_ns)
            del bound
            stage = "publication_readback"
            self.verify_published_plan(reference, size, digest)
            stage = "activation"
            payload = {"plan": reference.copy(), "authority_birth": self.authority_birth.copy(),
                       "control_endpoint": self.endpoints["control"]}
            self.verify_live()
            self.activation_issued = True
            ack = send_activation(self.manager, payload, self.deadline_ns)
            require(self.sdk.moment_ns() < self.deadline_ns, "ACTIVATION_ACK_DEADLINE")
            require(type(ack) is dict and set(ack) == {"manager_birth", "plan_sha256"}
                    and self.registration.live_shape(ack["manager_birth"])
                    and ack["manager_birth"] == self.manager_birth and ack["plan_sha256"] == digest,
                    "ACTIVATION_ACK_UNKNOWN")
            self.state = "MANAGER_PLAN_ACKNOWLEDGED_ORIGINALS_HELD"
            return {"state": self.state, "activation_issued": True, "plan": reference.copy()}
        except Exception as error:
            issue = error.args[0] if type(error) is ValueError and len(error.args) == 1 else None
            if (type(issue) is not str or not 0 < len(issue) <= 100
                    or any(char not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for char in issue)):
                issue = "ACTIVATION_COMPONENT_FAILURE"
            return {"state": self.state, "stage": stage, "issue": issue,
                    "activation_issued": self.activation_issued}
