"""Run one authority session without assuming ownership of the caller's originals."""

from copy import deepcopy


SESSION_FIELDS = {
    "manager_original", "manager_birth", "endpoints", "images", "directory_reference",
    "offer", "deadlines", "limits",
}
TERMINAL_ROLES = ("observer", "issuer", "entry")


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


class NativeAuthorityCycle:
    """Join the selected modules. The admitting launcher owns startup and final release."""

    def __init__(self, pins, session_fields, *, ready, independent_decision, manager_reference,
                 lane_limits, tail_deadline_ns):
        require(type(session_fields) is dict and set(session_fields) == SESSION_FIELDS
                and callable(ready) and callable(independent_decision) and callable(manager_reference),
                "AUTHORITY_CYCLE_INPUT")
        require(type(tail_deadline_ns) is int
                and pins.sdk.moment_ns() < tail_deadline_ns <= pins.api.budget.tail_until_ns
                and pins.api.budget.cleanup is False, "AUTHORITY_CYCLE_WORK_AND_TAIL")
        self.pins = pins
        self.fields = session_fields.copy()
        self.ready = ready
        self.independent_decision = independent_decision
        self.manager_reference = manager_reference
        self.lane_limits = lane_limits.copy()
        self.tail_deadline_ns = tail_deadline_ns
        self.state = "CREATED"
        self.session = None
        self.terminals = None

    def checked_decision(self, review, deadline):
        self.pins.recheck_originals()
        return self.independent_decision(review, deadline)

    def check_tail(self):
        require(self.pins.sdk.moment_ns() < self.tail_deadline_ns, "AUTHORITY_CYCLE_TAIL_DEADLINE")

    def run_once(self):
        require(self.state == "CREATED", "AUTHORITY_CYCLE_ALREADY_SPENT")
        self.state = "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY"
        stage = "sources"
        try:
            modules = self.pins.load_once()
            registration = modules["AuthorityRegistration"]
            self.session = modules["AuthoritySession"].QualifiedAuthoritySession(
                sdk=self.pins.sdk, api=self.pins.api, held=self.pins.held,
                registration=registration, channel=modules["AuthorityReferenceChannel"],
                witness=modules["CommitWitness"], references=modules["AuthorityReferenceServer"],
                records=modules["AuthorityDocumentRecords"],
                inspect_listener=modules["AuthorityListenerDescriptor"].listener_descriptor_reader,
                offer_start=self.checked_decision, **self.fields,
            )
            stage = "listener_admission"
            listeners = self.session.prepare()
            stage = "ready_confirmation"
            require(self.ready(deepcopy(listeners)) is True, "AUTHORITY_CYCLE_READY_UNCONFIRMED")
            stage = "independent_decision_delivery"
            session_receipt = self.session.serve_once()
            require(session_receipt["state"] == "DECISION_REFERENCE_DELIVERED_ORIGINALS_RETAINED",
                    "AUTHORITY_CYCLE_DECISION_RESULT")
            self.pins.api.budget.cleanup = True
            stage = "independent_terminals"
            births = {role: getattr(self.session, role + "_birth") for role in TERMINAL_ROLES}
            self.terminal_observer = modules["AuthorityTerminalObservation"].OriginalTerminalObservation(
                self.pins.sdk, self.pins.api, self.session.originals, births, registration.live_shape,
            )
            self.terminals = self.terminal_observer.observe_once(self.tail_deadline_ns)
            require(self.terminals["state"] == "ALL_ORIGINAL_TERMINALS_OBSERVED_HANDLES_HELD"
                    and set(self.terminals["terminals"]) == set(TERMINAL_ROLES)
                    and all(type(row["exit_code"]) is int and row["exit_code"] == 0
                            and row["terminal"]["in_job"] is False
                            for row in self.terminals["terminals"].values()),
                    "AUTHORITY_CYCLE_TERMINALS_INCOMPLETE_OR_NONZERO")
            stage = "manager_reference"
            self.check_tail()
            reference = self.manager_reference(self.tail_deadline_ns)
            self.check_tail()
            require(type(reference) is dict, "AUTHORITY_CYCLE_MANAGER_REFERENCE_REQUIRED")
            stage = "stream_originals"
            require(len(self.session.namespace_pins) == 1, "AUTHORITY_CYCLE_CONTROL_DIRECTORY_ORIGINAL")
            original_directory, directory_ref = self.session.namespace_pins[0]
            self.stream_verifier = modules["AuthorityTerminalStreamEvidence"].TerminalStreamEvidence(
                self.pins.sdk, self.pins.api, self.pins.held, self.session.ordinary, original_directory,
                directory_ref, self.lane_limits, self.tail_deadline_ns,
            )
            streams = self.stream_verifier.verify_once(self.terminals, reference)
            require(streams["state"] == "ORIGINAL_TERMINALS_AND_SIX_RAW_ARCHIVES_BOUND",
                    "AUTHORITY_CYCLE_STREAM_RESULT")
            stage = "final_source_recheck"
            self.check_tail()
            self.pins.recheck_originals()
            self.check_tail()
            self.state = "TERMINAL_EVIDENCE_BOUND_ORIGINALS_HELD"
            return {"state": self.state, "authority": session_receipt["authority_birth"],
                    "terminals": self.terminals, "verified_streams": streams["streams"]}
        except Exception as error:
            self.pins.api.budget.cleanup = True
            issue = error.args[0] if type(error) is ValueError and len(error.args) == 1 else None
            if type(issue) is str and len(issue) <= 100:
                issue = issue.partition(":")[0]
            known = (type(issue) is str and len(issue) <= 100 and issue.isascii()
                     and all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for c in issue))
            return {"state": self.state, "stage": stage,
                    "issue": issue if known else type(error).__name__[:48], "terminals": self.terminals}
