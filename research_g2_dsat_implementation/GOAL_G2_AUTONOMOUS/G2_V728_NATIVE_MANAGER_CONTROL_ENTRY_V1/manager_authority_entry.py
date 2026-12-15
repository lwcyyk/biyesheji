"""Attach the management entry to a retained independent authority original."""


CHANNEL_LIMITS = {
    "maximum_request", "maximum_response", "maximum_polls", "interval_ns",
}


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


class ManagerAuthorityEntry:
    """Use one control connection and keep transport custody with the launcher."""

    def __init__(self, sdk, transport_api, held, *, endpoint_module, channel_module, registration,
                 manager_module, protected_plan, manager_birth, authority_original, authority_birth,
                 control_name, channel_limits):
        require(registration.live_shape(manager_birth) and registration.live_shape(authority_birth)
                and manager_birth["pid"] != authority_birth["pid"]
                and not manager_birth["in_job"] and not authority_birth["in_job"]
                and not authority_original.closed and registration.valid_endpoint(control_name),
                "MANAGER_CONTROL_ORIGINAL_SCOPE")
        require(type(channel_limits) is dict and set(channel_limits) == CHANNEL_LIMITS
                and all(type(value) is int and value > 0 for value in channel_limits.values())
                and 4 < channel_limits["maximum_request"] <= sdk.MAX_RECORD
                and channel_limits["maximum_response"] <= sdk.MAX_RECORD - 4,
                "MANAGER_CONTROL_CHANNEL_LIMITS")
        require(type(protected_plan) is dict and set(protected_plan) >= {"path", "identity", "bytes", "sha256"}
                and callable(manager_module.run_positive_manager), "MANAGER_CONTROL_APPROVED_PLAN_REFERENCE")
        self.sdk, self.transport_api, self.held = sdk, transport_api, held
        self.endpoint_module, self.channel_module, self.registration = endpoint_module, channel_module, registration
        self.manager_module = manager_module
        self.protected_plan = protected_plan.copy()
        self.manager_birth = manager_birth.copy()
        self.authority_original = authority_original
        self.authority_birth = authority_birth.copy()
        self.control_name = control_name
        self.channel_limits = channel_limits.copy()
        self.pipe = None
        self.channel = None
        self.state = "CREATED"

    def run_once(self, deadline_ns):
        require(self.state == "CREATED", "MANAGER_CONTROL_ALREADY_SPENT")
        self.state = "UNKNOWN_NO_RETRY"
        stage = "admission"
        try:
            require(self.sdk.moment_ns() < deadline_ns <= self.transport_api.budget.work_until_ns,
                    "MANAGER_CONTROL_CONNECT_DEADLINE")
            manager = self.sdk.verified_admin(self.transport_api, job_free=True)["process"]
            require(manager == self.manager_birth, "MANAGER_CONTROL_EXECUTOR_ORIGINAL")
            self.registration.verify_original(self.transport_api, self.authority_original, self.authority_birth)
            stage = "control_connect"
            endpoint = self.endpoint_module.ObserverAuthorityEndpoint(
                self.sdk, self.transport_api, self.control_name,
            )
            self.pipe = endpoint.connect(self.held, self.authority_original, self.authority_birth, deadline_ns)
            self.channel = self.channel_module.AuthorityReferenceChannel(
                self.sdk, self.transport_api, self.pipe, self.authority_original,
                self.authority_birth, **self.channel_limits,
            )
            registrar = self.registration.AuthorityRegistrationClient(self.channel)
            stage = "manager_entry"
            code = self.manager_module.run_positive_manager(
                self.protected_plan, self.authority_original, self.pipe, registrar, registrar.register_issuer,
            )
            require(type(code) is int, "MANAGER_CONTROL_EXIT_UNKNOWN")
            if code != 0:
                return {"state": self.state, "stage": stage, "manager_exit": code}
            require(self.channel.phase is None and self.channel.sequence == 2,
                    "MANAGER_CONTROL_BOTH_REGISTRATIONS_UNCONFIRMED")
            self.state = "MANAGER_RETURNED_CONTROL_ORIGINALS_HELD"
            return {"state": self.state, "manager_exit": code, "completed_control_exchanges": 2}
        except Exception as error:
            issue = error.args[0] if type(error) is ValueError and len(error.args) == 1 else None
            if type(issue) is str and len(issue) <= 100:
                issue = issue.partition(":")[0]
            known = (type(issue) is str and len(issue) <= 100 and issue.isascii()
                     and all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for c in issue))
            return {"state": self.state, "stage": stage, "issue": issue if known else type(error).__name__[:48]}
