"""V1 outer read-only review. Stored checked results are inputs, never new executions."""

from collections.abc import Mapping
from dataclasses import dataclass

from .fo_adapter import InputBinding, verify_input_manifest
from .fo_regression import F4_MUTANTS


INVALID_F4_FIXTURES = {"EMPTY_POST_INVALID", "PARTIAL_POST_INVALID"}
F1_MONITORS = tuple(f"INV{i}" for i in range(1, 9))
F1_REPLAY_RELATION = "SAME_FROZEN_F1_TRANSITION_RELATION"
F4_REFERENCE = "FROZEN_INDEPENDENT_TRACE_REF"
THRESHOLDS = {(h, m) for h in (0, 1, 2) for m in range(21)}


@dataclass(frozen=True)
class Review:
    status: str
    blockers: tuple[str, ...]
    independent_semantics_executed: bool = False
    formal_acceptance: bool = False


def verify_inputs(manifest_bytes: bytes, retained_inputs: Mapping[str, bytes]) -> tuple[InputBinding, ...]:
    return verify_input_manifest(manifest_bytes, retained_inputs)


def _sha_field(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _reference_shape(value: object, valid_input: bool) -> bool:
    if not isinstance(value, dict) or value.get("valid") is not valid_input or "optimum" not in value:
        return False
    policies = value.get("policies")
    if not valid_input:
        return type(policies) is int and policies == 0 and value["optimum"] is None
    records = value.get("policy_records")
    return (
        type(policies) is int and policies > 0 and isinstance(records, list) and len(records) == policies
        and all(isinstance(record, dict) and type(record.get("policy_index")) is int
                and record["policy_index"] == index and type(record.get("ok")) is bool
                and _sha_field(record.get("first_failure_hash")) for index, record in enumerate(records))
        and "first_failure" in value and "witness" in value
        and (value["optimum"] is None or type(value["optimum"]) is int and value["optimum"] >= 0)
    )


def _review_f4_mutant(binding: InputBinding, report: Mapping[str, object], mutant: str) -> Review:
    if (binding.recipe_id, mutant) not in F4_MUTANTS or report.get("mutant") != mutant:
        return Review("FAIL", ("F4_MUTATION_IDENTITY_MISMATCH",))
    h, m = report.get("h"), report.get("m")
    candidate, reference = report.get("candidate"), report.get("reference")
    valid_input = binding.recipe_id not in INVALID_F4_FIXTURES
    if (
        report.get("status") != "COUNTEREXAMPLE_FOUND" or type(h) is not int or type(m) is not int
        or (h, m) not in THRESHOLDS or not isinstance(candidate, dict) or type(candidate.get("valid")) is not bool
        or not _reference_shape(reference, valid_input)
    ):
        return Review("INCOMPLETE", ("F4_MUTANT_REFERENCE_OR_WITNESS_MISSING",))
    optimum = reference["optimum"]
    expected = optimum is not None and optimum <= m if valid_input else None
    differs = candidate["valid"] != valid_input or (valid_input and candidate.get("feasible") is not expected)
    if candidate["valid"] and candidate.get("feasible") is True:
        replay = report.get("reference_replay")
        strategy = candidate.get("strategy")
        if not isinstance(replay, dict) or not isinstance(strategy, dict) or type(replay.get("ok")) is not bool:
            return Review("INCOMPLETE", ("F4_MUTANT_REPLAY_MISSING",))
        worst = replay.get("worst_cost")
        differs = differs or replay["ok"] is False or type(worst) is not int or worst > m or worst != strategy.get("claimed_worst_cost")
    if not differs:
        return Review("FAIL", ("F4_EXPECTED_MUTANT_DIFFERENTIAL_NOT_PROVED",))
    return Review("RAW_MUTANT_REVIEW_OK", ())


def replay_and_check(
    binding: InputBinding,
    report: Mapping[str, object],
    *,
    f1_mutant: bool = False,
    f1_replay_origin: str | None = None,
    f4_reference_origin: str | None = None,
    f4_mutant: str | None = None,
) -> Review:
    """Check retained replay evidence and report shape; never invoke replay or REF."""
    if binding.model == "F1":
        if f1_mutant is not binding.recipe_id.startswith("M_") or f4_mutant is not None:
            return Review("FAIL", ("F1_MUTATION_SCOPE_MISMATCH",))
        if report.get("name") != binding.recipe_id or report.get("input_sha256") != binding.sha256:
            return Review("FAIL", ("F1_RAW_INPUT_BINDING_MISMATCH",))
        if f1_mutant:
            replay = report.get("replay")
            if (
                f1_replay_origin != F1_REPLAY_RELATION or report.get("status") != "COUNTEREXAMPLE_FOUND"
                or not report.get("trace") or not report.get("violations")
                or not isinstance(replay, dict) or replay.get("reproduced") is not True
                or replay.get("final_violations") != report.get("violations")
            ):
                return Review("INCOMPLETE", ("F1_EXPECTED_MUTANT_AND_SAME_RELATION_REPLAY_NOT_PROVED",))
            return Review("RAW_MUTANT_REVIEW_OK", ())
        if report.get("status") != "PASS_BOUNDED":
            return Review("INCOMPLETE", ("F1_NOT_EXHAUSTED_OR_FAILURE",))
        checked = report.get("checked")
        v, n = report.get("visited"), report.get("distinct")
        if (
            not isinstance(checked, list) or tuple(checked) != F1_MONITORS
            or report.get("violations") != [] or type(v) is not int or type(n) is not int or v < 1 or v != n
        ):
            return Review("INCOMPLETE", ("F1_QUEUE_EXHAUSTION_OR_MONITOR_LIST_UNESTABLISHED",))
        return Review("RAW_BOUNDED_REVIEW_OK", ())
    if binding.model != "F4" or f4_reference_origin != F4_REFERENCE:
        return Review("INCOMPLETE", ("FROZEN_REFERENCE_PROVENANCE_MISSING",))
    lock = report.get("input")
    if report.get("id") != binding.recipe_id or not isinstance(lock, dict) or lock.get("sha256") != binding.sha256:
        return Review("FAIL", ("F4_RAW_INPUT_BINDING_MISMATCH",))
    if f4_mutant is not None:
        return _review_f4_mutant(binding, report, f4_mutant)
    rows = report.get("threshold_rows")
    ref = report.get("reference")
    if report.get("status") != "PASS_BOUNDED" or not isinstance(rows, list) or not isinstance(ref, dict):
        return Review("INCOMPLETE", ("F4_REPORT_INCOMPLETE",))
    if len(rows) != 63 or set(ref) != {"0", "1", "2"}:
        return Review("INCOMPLETE", ("F4_THRESHOLD_OR_REFERENCE_SCOPE_MISMATCH",))
    valid_input = binding.recipe_id not in INVALID_F4_FIXTURES
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            return Review("FAIL", ("MALFORMED_THRESHOLD_ROW",))
        h, m = row.get("h"), row.get("m")
        if type(h) is not int or type(m) is not int or (h, m) not in THRESHOLDS or (h, m) in seen:
            return Review("FAIL", ("DUPLICATE_OR_OUT_OF_DOMAIN_THRESHOLD",))
        seen.add((h, m))
        independent = ref[str(h)]
        if not _reference_shape(independent, valid_input):
            return Review("FAIL", ("REFERENCE_INPUT_VALIDITY_OR_RAW_POLICY_SCOPE_MISMATCH",))
        optimum = independent["optimum"]
        if optimum is not None and (not valid_input or type(optimum) is not int or optimum < 0):
            return Review("FAIL", ("INVALID_REFERENCE_COST",))
        expected = optimum is not None and optimum <= m if valid_input else None
        if row.get("reference_feasible") is not expected or "mismatch" in row:
            return Review("FAIL", ("F4_REFERENCE_DISAGREEMENT",))
        for algorithm in ("dp", "compressed"):
            claim = row.get(algorithm)
            if not isinstance(claim, dict) or claim.get("valid") is not valid_input or (valid_input and claim.get("feasible") is not expected):
                return Review("FAIL", ("DP_AND_TRACE_REF_DIFFER",))
            if expected is True:
                replay = row.get(algorithm + "_reference_replay")
                strategy = claim.get("strategy")
                if not isinstance(replay, dict) or not isinstance(strategy, dict) or replay.get("ok") is not True:
                    return Review("INCOMPLETE", ("F4_REQUIRED_REFERENCE_WITNESS_ABSENT",))
                worst = replay.get("worst_cost")
                if type(worst) is not int or not 0 <= worst <= m or worst != strategy.get("claimed_worst_cost"):
                    return Review("FAIL", ("F4_WITNESS_COST_DISAGREEMENT",))
    return Review("RAW_BOUNDED_REVIEW_OK", ())


def review_complete_scope(
    bindings: tuple[InputBinding, ...],
    case_reviews: Mapping[str, Review],
    f4_mutant_reviews: Mapping[tuple[str, str], Review],
    *,
    key_tuple_count: int | None,
    raw_and_exit_bound: bool | None,
    outer_review_identity_bound: bool | None,
) -> Review:
    recipes = {b.recipe_id for b in bindings}
    if len(bindings) != 92 or len(recipes) != 92 or set(case_reviews) != recipes:
        return Review("INCOMPLETE", ("92_CASE_OUTPUT_SCOPE_UNESTABLISHED",))
    for b in bindings:
        need = "RAW_MUTANT_REVIEW_OK" if b.model == "F1" and b.recipe_id.startswith("M_") else "RAW_BOUNDED_REVIEW_OK"
        if case_reviews[b.recipe_id].status != need:
            return Review("INCOMPLETE", ("FAILED_OR_MISSING_PER_CASE_REVIEW",))
    if set(f4_mutant_reviews) != set(F4_MUTANTS) or any(r.status != "RAW_MUTANT_REVIEW_OK" for r in f4_mutant_reviews.values()):
        return Review("INCOMPLETE", ("F4_MUTATION_CALIBRATION_UNESTABLISHED",))
    if type(key_tuple_count) is not int or key_tuple_count != 72 or raw_and_exit_bound is not True or outer_review_identity_bound is not True:
        return Review("INCOMPLETE", ("KEY_SCOPE_EXTERNAL_EXIT_OR_IDENTITY_UNESTABLISHED",))
    return Review("V1_READBACK_SHAPE_ONLY", ("INDEPENDENT_SCOPE_AND_FORMAL_ADMISSION_REQUIRED",))

