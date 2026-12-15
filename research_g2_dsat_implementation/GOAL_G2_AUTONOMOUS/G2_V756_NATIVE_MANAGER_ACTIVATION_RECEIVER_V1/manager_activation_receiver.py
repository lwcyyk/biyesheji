"""Receive one protected manager plan and hand the same object to V728."""

from pathlib import Path
import re


CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
LEAF = re.compile(r"g2_native_manager_plan_[0-9a-f]{32}\.json")
BOUND_STEPS = (("receive", "activate"), ("send", "ack"))


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def hex_text(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


class ManagerActivationReceiver:
    """The qualified outer retains the originally hashed read-only plan lease."""

    def __init__(self, sdk, api, held, *, lane, manager_birth, launcher_birth,
                 authority_original, authority_birth, registration, control_name,
                 parent_reference, ordinary_token, expected_plan, entry_module,
                 endpoint_module, channel_module, manager_module, channel_limits):
        require(registration.live_shape(manager_birth) and registration.live_shape(launcher_birth)
                and registration.live_shape(authority_birth)
                and not any(row["in_job"] for row in (manager_birth, launcher_birth, authority_birth))
                and len({row["pid"] for row in (manager_birth, launcher_birth, authority_birth)}) == 3,
                "MANAGER_ACTIVATION_PROCESS_SCOPE")
        require(lane.steps == BOUND_STEPS and lane.peer_birth == launcher_birth and lane.api is api
                and not authority_original.closed and not ordinary_token.closed
                and registration.valid_endpoint(control_name), "MANAGER_ACTIVATION_BOUND_LANE")
        expected_plan = Path(expected_plan)
        require(expected_plan.parent == CODE and LEAF.fullmatch(expected_plan.name) is not None,
                "MANAGER_ACTIVATION_FIXED_PLAN")
        require(type(parent_reference) is dict and parent_reference.get("path") == str(CODE)
                and hex_text(parent_reference.get("identity"), 48), "MANAGER_ACTIVATION_PARENT_REFERENCE")
        self.sdk, self.api, self.held, self.lane = sdk, api, held, lane
        self.registration = registration
        self.manager_birth, self.authority_birth = manager_birth.copy(), authority_birth.copy()
        self.authority = authority_original
        self.control_name, self.ordinary = control_name, ordinary_token
        self.parent_reference, self.expected_plan = parent_reference.copy(), expected_plan
        self.entry_module, self.endpoint_module, self.channel_module = entry_module, endpoint_module, channel_module
        self.manager_module, self.channel_limits = manager_module, channel_limits.copy()
        self.state = "CREATED"
        self.plan_original = None
        self.ack_sent = False

    def verify_plan_lease(self, record):
        require(type(record) is dict and set(record) == {"path", "identity", "bytes", "sha256"}
                and record["path"] == str(self.expected_plan) and hex_text(record["identity"], 48)
                and hex_text(record["sha256"], 64) and type(record["bytes"]) is int
                and 0 < record["bytes"] <= 131072, "MANAGER_ACTIVATION_PLAN_REFERENCE")
        api = self.api
        parent = self.held.enter_context(api.open(CODE, 0x120081, directory=True, share=3))
        parent_id = api.identity(parent, CODE, directory=True)
        protection = api.descriptor(parent)
        mask = api.allowed_mask(protection["raw"], self.ordinary)
        expected = self.parent_reference
        require(parent_id["identity"] == expected["identity"] and protection["protected"]
                and protection["owner"] == expected["owner"] == "S-1-5-32-544"
                and protection["sha256"] == expected["descriptor_sha256"]
                and mask == expected["ordinary_maximum"] and not mask & 0xD0156,
                "MANAGER_ACTIVATION_PARENT_CHANGED")
        original = self.held.enter_context(api.open(self.expected_plan, 0x80020080, share=1))
        self.plan_original = original
        first = api.identity(original, self.expected_plan, require_unique_link=True)
        require((first["identity"], first["bytes"]) == (record["identity"], record["bytes"]),
                "MANAGER_ACTIVATION_PLAN_ORIGINAL_CHANGED")
        descriptor = api.descriptor(original)
        ordinary = api.allowed_mask(descriptor["raw"], self.ordinary)
        require(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"] and not ordinary & 0xD0156,
                "MANAGER_ACTIVATION_PLAN_PROTECTION")
        api.source_end_identity(original, first)

    def run_once(self, deadline):
        require(self.state == "CREATED", "MANAGER_ACTIVATION_ALREADY_SPENT")
        self.state = "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY"
        stage = "verify_actor"
        try:
            require(self.sdk.moment_ns() < deadline <= self.api.budget.work_until_ns, "MANAGER_ACTIVATION_DEADLINE")
            require(self.sdk.verified_admin(self.api, job_free=True)["process"] == self.manager_birth,
                    "MANAGER_ACTIVATION_WRONG_MANAGER")
            self.registration.verify_original(self.api, self.authority, self.authority_birth)
            stage = "receive_plan"
            activation = self.lane.step("receive", "activate", deadline)
            require(activation["authority_birth"] == self.authority_birth
                    and activation["control_endpoint"] == self.control_name, "MANAGER_ACTIVATION_AUTHORITY_CHANGED")
            record = activation["plan"]
            stage = "pin_plan"
            self.verify_plan_lease(record)
            self.registration.verify_original(self.api, self.authority, self.authority_birth)
            entry = self.entry_module.ManagerAuthorityEntry(
                self.sdk, self.api, self.held, endpoint_module=self.endpoint_module, channel_module=self.channel_module,
                registration=self.registration, manager_module=self.manager_module, protected_plan=record,
                manager_birth=self.manager_birth, authority_original=self.authority, authority_birth=self.authority_birth,
                control_name=self.control_name, channel_limits=self.channel_limits,
            )
            stage = "acknowledge_held_plan"
            self.lane.step("send", "ack", deadline, {"manager_birth": self.manager_birth, "plan_sha256": record["sha256"]})
            self.ack_sent = True
            stage = "manager_entry"
            result = entry.run_once(deadline)
            if result["state"] == "MANAGER_RETURNED_CONTROL_ORIGINALS_HELD":
                self.state = result["state"]
            return {"state": self.state, "ack_sent": self.ack_sent, "entry": result}
        except Exception as error:
            issue = error.args[0] if type(error) is ValueError and len(error.args) == 1 else None
            if (type(issue) is not str or not 0 < len(issue) <= 100
                    or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for c in issue)):
                issue = "MANAGER_ACTIVATION_COMPONENT_FAILURE"
            return {"state": self.state, "ack_sent": self.ack_sent, "stage": stage, "issue": issue}
