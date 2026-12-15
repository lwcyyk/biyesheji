"""Static qualification specifications. Every scenario is NOT_RUN."""

from dataclasses import dataclass


RESOURCE_SPEC_SHA256 = "9df86ec66f65721a8a157b97f93af04e8788d80449af809241cd6408ed3d177b"
F1_MUTANTS = (
    "double_child", "drop_rho", "drop_hist", "drop_dedup", "stale_cache",
    "reset_budget", "ready_confusion", "rollback", "relabel_origin",
)
F4_MUTANTS = (
    ("COST1", "stagewise_max"), ("CE5_FULL", "drop_mode"),
    ("EMPTY_POST_INVALID", "empty_post"), ("PARTIAL_POST_INVALID", "empty_post"),
    ("OPEN_UNKNOWN", "ignore_unknown"), ("NONUNIFORM", "worldwise"),
    ("REAL_QUERY_COST", "zero_query_cost"), ("PREFIX_BAD", "ignore_prefix"),
    ("QUOTA_MODE", "drop_permission"), ("MISSING_OBSERVATION", "omit_observation"),
)


@dataclass(frozen=True)
class Scenario:
    case_id: str
    trigger: str
    future_stimulus: str
    expected_static_condition: str
    required_independent_witness: str
    execution_status: str = "NOT_RUN"
    observed: str | None = None


def resource_boundary_cases() -> tuple[Scenario, ...]:
    rows = (
        ("N_PLUS_1", "request the first visit beyond a fully debited limit", "durable denial before semantic work", "readback of ordered charged prefix, denial event and absent next-phase grant"),
        ("COUNTER_CORRUPTION", "supply a damaged bound counter or ambiguous debit", "latch, keep charged prefix, no reset or regrant", "raw invalid bytes and independent ledger-prefix check"),
        ("MEMORY_OVERFLOW", "reach the isolated worker or supervision-tree limit", "contain failure before further admission", "kernel memory events, participating identities and actual exit"),
        ("DESCENDANT_ESCAPE", "probe a new descendant in the independently approved synthetic isolation", "no escape to an unaccounted group", "kernel cgroup and PID/start-ticks census through termination"),
        ("FD_OVERFLOW", "reach the aggregate admitted descriptor profile", "deny further work and keep partial capture state", "identity-bound FD census and original failure receipt"),
        ("STDOUT_OVERFLOW", "reach the original stdout capture limit plus one", "latch, preserve only actual raw prefix, evidence incomplete or unknown", "raw prefix, reserved bytes and independent stdout capture/termination receipt"),
        ("STDERR_OVERFLOW", "reach the original stderr capture limit plus one", "same binary preservation and fail-closed condition", "raw binary prefix, reserved bytes and independent stderr receipt"),
        ("DISK_OUTPUT_OVERFLOW", "place the next saved byte or file above total/area cap", "deny before write, account active/failed staging and archive overlaps", "per-writer peak file/byte inventory plus raw denial"),
        ("MODEL_CRASH", "end a synthetic worker or supervision component abnormally", "new grants close, causes and unknown exits stay separate", "external PID1/outer observation, raw surviving evidence"),
        ("ORACLE_EXCEPTION", "present expected, differential or exception results using synthetic evidence", "mismatch or exception closes next phase, no synthetic model PASS", "preserved comparison originals and independent phase verdict"),
        ("TIMEOUT_CHILD_SURVIVES", "observe an approved synthetic timeout with child remaining or unknown", "retain failure and unknown or failed exit axis", "kernel survivor/exit evidence, independent elapsed observations"),
        ("RESTART_AFTER_CLOSE", "offer a previously closed epoch or consumed grant again", "deny without reset/refund/restart", "persisted close marker, epoch and external denial"),
    )
    suffix = "; no accepted PASS_FORMAL_ONLY"
    return tuple(Scenario(f"FR-{i:02d}", trigger, stimulus, expected + suffix, proof)
                 for i, (trigger, stimulus, expected, proof) in enumerate(rows, 1))


def mutation_coverage() -> tuple[Scenario, ...]:
    f1 = tuple(Scenario(f"F1-M-{i:02d}", "F1_MUTANT_MISS", name,
                        "expected verified mutant counterexample calibrates; miss blocks F4",
                        "raw trace, frozen same-relation edge replay and final monitor")
               for i, name in enumerate(F1_MUTANTS, 1))
    f4 = tuple(Scenario(f"F4-M-{i:02d}", "F4_MUTANT_MISS", f"{case}:{mutant}",
                        "expected differential evidence required; missing evidence blocks formal success",
                        "DP witness or invalidity mismatch and frozen independent TRACE-REF originals")
               for i, (case, mutant) in enumerate(F4_MUTANTS, 1))
    return f1 + f4


def namespace_negative() -> tuple[Scenario, ...]:
    return (
        Scenario("NS-01", "STALE_IDENTITY", "use old PID/boot/start ticks/epoch evidence",
                 "pre-entry rejection without business work", "trusted kernel identity and original decision"),
        Scenario("NS-02", "RAW_EXPORT_OR_PARENT_FAILURE", "lose the active writer or the close notification",
                 "latch before new grant; outer manager verifies stop; unknown axes stay unknown",
                 "external stop, reaping, surviving raw prefix and accounting evidence"),
        Scenario("NS-03", "EARLY_PHASE_WITH_F1_GAP", "attempt F4 before accepted F1 and independent review",
                 "deny without stage advancement or refund", "bound stage receipts and original complete denial"),
    )

