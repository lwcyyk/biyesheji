"""Observe three retained process originals during one authorized tail window."""

ROLES = ("observer", "issuer", "entry")
MAX_WAIT_MS = 0xFFFFFFFE


def require(condition, code):
    if not condition:
        raise ValueError(code)


class OriginalTerminalObservation:
    """Borrow originals. The caller owns both stream collection and disposition."""

    def __init__(self, sdk, api, originals, births, validate_birth):
        require(type(originals) is dict and type(births) is dict
                and set(originals) == set(births) == set(ROLES)
                and all(validate_birth(birth) for birth in births.values()),
                "AUTHORITY_TERMINALS_INPUT")
        require(all(not process.closed for process in originals.values())
                and len({process.value for process in originals.values()}) == len(ROLES)
                and len({birth["pid"] for birth in births.values()}) == len(ROLES),
                "AUTHORITY_TERMINALS_DISTINCT_ORIGINALS")
        self.sdk = sdk
        self.api = api
        self.originals = originals.copy()
        self.births = {role: birth.copy() for role, birth in births.items()}
        self.spent = False
        self.confirmed = {}

    def observe_once(self, deadline_ns):
        require(not self.spent, "AUTHORITY_TERMINAL_OBSERVATION_SPENT")
        now = self.sdk.moment_ns()
        require(type(deadline_ns) is int and now < deadline_ns <= self.api.budget.tail_until_ns,
                "AUTHORITY_TERMINAL_TAIL_WINDOW")
        self.spent = True

        for role in ROLES:
            original = self.originals[role]
            stage = "wait"
            try:
                remaining = deadline_ns - self.sdk.moment_ns()
                if remaining <= 0:
                    return self.report("UNKNOWN_ORIGINALS_RETAINED", role, "TAIL_DEADLINE")
                wait_ms = min(MAX_WAIT_MS, remaining // 1_000_000)
                require(not original.closed, "AUTHORITY_TERMINAL_ORIGINAL_RELEASED")
                if not self.api.wait(original, wait_ms, tail=True):
                    return self.report("UNKNOWN_ORIGINALS_RETAINED", role, "WAIT_TIMEOUT")
                if self.sdk.moment_ns() >= deadline_ns:
                    return self.report("UNKNOWN_ORIGINALS_RETAINED", role, "TAIL_DEADLINE")
                stage = "terminal"
                terminal = self.api.terminal_fingerprint(original, self.births[role])
                exit_code = self.api.exit_code(original)
                if self.sdk.moment_ns() >= deadline_ns:
                    return self.report("UNKNOWN_ORIGINALS_RETAINED", role, "TAIL_DEADLINE")
                self.confirmed[role] = {"terminal": terminal, "exit_code": exit_code}
            except Exception as error:
                issue = {"stage": stage, "type": type(error).__name__[:48]}
                return self.report("UNKNOWN_ORIGINALS_RETAINED", role, issue)
        return self.report("ALL_ORIGINAL_TERMINALS_OBSERVED_HANDLES_HELD")

    def report(self, state, incomplete_role=None, issue=None):
        return {
            "state": state,
            "terminals": {role: {"terminal": value["terminal"].copy(), "exit_code": value["exit_code"]}
                          for role, value in self.confirmed.items()},
            "incomplete_role": incomplete_role,
            "issue": issue,
        }
