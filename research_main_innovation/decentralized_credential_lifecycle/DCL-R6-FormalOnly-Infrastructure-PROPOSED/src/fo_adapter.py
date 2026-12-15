"""Static FORMAL_ONLY input and stage contract. No model imports or execution."""

import ast
from collections.abc import Mapping
from dataclasses import dataclass
import hashlib
import json
import re


MANIFEST_SHA256 = "99010f906568befb7092f661eb357d67b04b7fbf5c49c78ee86632961d957174"
SOURCE_LOCKS = (
    ("f1_model.py", "5669c8486d00f56085ef1a69ad7b40c3fc328bd41ae1a8424f1cd68018911d35", ("initial", "successors", "key_scenario")),
    ("f1_check.py", "1ed89b7da8a03593d49cd91c409e161eb8a118584d8e066423feefbaf6e21645", ("violations", "run", "replay")),
    ("run_batch.py", "c88fc3b07e6feddf5d2aa96adf3b3b63fc3f6f9897d585f42d6882a5279a63e7", ("run",)),
    ("compare.py", "3848301c699b5a25a284e5747bb37d38d61ddb144cf49e0506e3ea82a5b7244f", ("fixtures", "generated", "check_case", "mutant_case")),
    ("f4_dp.py", "a07194f1dbec98efc2932186777f5bdb084012e3d8b5784d9b3c27b6ecbb50c5", ("validate", "decide")),
    ("f4_reference.py", "9d1fcbc5752bfe7c6cd0308fb06a838174834dfe0b2f23a75c352418c3047e2b", ("input_problem", "interpret", "solve")),
    ("guard.py", "30a8443ded71e02325362f16eb2cc3547153f34426a7975dd9e9762b42fbc099", ("require_formal_admission",)),
)
STAGES = (
    "PRECHECK", "SUPERVISION_QUALIFIED", "F1", "F1_INDEPENDENT_REVIEW",
    "F4", "F4_INDEPENDENT_REVIEW", "TERMINAL_SEAL",
)


@dataclass(frozen=True)
class InputBinding:
    model: str
    recipe_id: str
    relative_path: str
    sha256: str
    byte_count: int


@dataclass(frozen=True)
class PhaseReceipt:
    phase: str
    run_epoch: str
    manifest_sha256: str
    outcome: str
    coverage_complete: bool
    independent_review_complete: bool


@dataclass(frozen=True)
class StagePlan:
    next_candidate: str | None
    formally_authorized: bool
    blockers: tuple[str, ...]


def _unique_object(pairs):
    value = {}
    for key, entry in pairs:
        if key in value:
            raise ValueError("duplicate JSON key")
        value[key] = entry
    return value


def load_locked_functions(source_bytes: Mapping[str, bytes]) -> tuple[tuple[str, str, int, int], ...]:
    """Return frozen source/function positions after SHA and AST checks; never load callables."""
    if set(source_bytes) != {name for name, _, _ in SOURCE_LOCKS}:
        raise ValueError("wrong frozen source set")
    bound = []
    for name, digest, functions in SOURCE_LOCKS:
        raw = source_bytes[name]
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"source hash mismatch: {name}")
        nodes = ast.parse(raw, filename=name).body
        for function in functions:
            matches = [n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == function]
            if len(matches) != 1 or matches[0].end_lineno is None:
                raise ValueError(f"missing or ambiguous function: {name}:{function}")
            bound.append((name, function, matches[0].lineno, matches[0].end_lineno))
    return tuple(bound)


def verify_input_manifest(manifest_bytes: bytes, input_bytes: Mapping[str, bytes]) -> tuple[InputBinding, ...]:
    """Check the exact frozen manifest and its byte mapping, without opening paths."""
    if hashlib.sha256(manifest_bytes).hexdigest() != MANIFEST_SHA256:
        raise ValueError("untrusted input manifest")
    entries = json.loads(manifest_bytes, object_pairs_hook=_unique_object)["entries"]
    source_hashes = {name: digest for name, digest, _ in SOURCE_LOCKS}
    bindings = []
    keys = set()
    recipes = set()
    counts = {"F1": 0, "F4": 0}
    for row in entries:
        model, recipe, key = row["model"], row["recipe_id"], row["relative"]
        if model not in counts or re.fullmatch(r"[A-Za-z0-9_]+", recipe) is None:
            raise ValueError("unapproved model or recipe")
        if key != f"inputs/{model}/{recipe}.json" or key in keys or recipe in recipes:
            raise ValueError("unapproved or duplicate input path")
        if key not in input_bytes:
            raise ValueError(f"missing frozen input: {key}")
        keys.add(key)
        recipes.add(recipe)
        counts[model] += 1
        references = row["source_references"]
        names = {pin["path"].replace(chr(92), "/").rsplit("/", 1)[-1] for pin in references}
        expected = {"f1_model.py", "f1_check.py", "run_batch.py"} if model == "F1" else {"compare.py", "f4_dp.py", "f4_reference.py"}
        if names != expected or len(references) != len(expected):
            raise ValueError(f"incorrect frozen model binding: {key}")
        for pin in references:
            name = pin["path"].replace(chr(92), "/").rsplit("/", 1)[-1]
            if source_hashes.get(name) != pin["sha256"]:
                raise ValueError(f"bad frozen source reference: {name}")
        raw = input_bytes[key]
        if hashlib.sha256(raw).hexdigest() != row["sha256"] or len(raw) != row["bytes"]:
            raise ValueError(f"frozen input mismatch: {key}")
        value = json.loads(raw, object_pairs_hook=_unique_object)
        if model == "F1" and json.dumps(value, sort_keys=True) != json.dumps(row["original_parameters"], sort_keys=True):
            raise ValueError(f"frozen F1 parameters mismatch: {key}")
        if model == "F4" and (not isinstance(value, dict) or value.get("id") != recipe):
            raise ValueError(f"frozen F4 fixture identity mismatch: {key}")
        bindings.append(InputBinding(model, recipe, key, row["sha256"], len(raw)))
    if counts != {"F1": 15, "F4": 77} or set(input_bytes) != keys or sum(b.byte_count for b in bindings) != 241025:
        raise ValueError("coverage differs from frozen input scope")
    return tuple(bindings)


def execute_F1_then_F4(
    receipts: tuple[PhaseReceipt, ...], *, run_epoch: str, failure_latched: bool | None,
) -> StagePlan:
    """Review one ordered receipt prefix. A consistent prefix cannot authorize execution."""
    closed = ("DRAFT_ONLY", "FORMAL_RESOURCE_AND_EXECUTION_GATES_REQUIRED")
    if failure_latched is not False or not run_epoch:
        return StagePlan(None, False, closed + ("FAILURE_LATCHED_OR_UNKNOWN",))
    if len(receipts) > len(STAGES):
        return StagePlan(None, False, closed + ("PHASE_ORDER_INVALID",))
    for phase, receipt in zip(STAGES, receipts):
        if receipt.phase != phase or receipt.run_epoch != run_epoch or receipt.manifest_sha256 != MANIFEST_SHA256:
            return StagePlan(None, False, closed + ("PHASE_IDENTITY_OR_ORDER_MISMATCH",))
        if receipt.outcome != "PASS" or receipt.coverage_complete is not True:
            return StagePlan(None, False, closed + ("FAILED_UNKNOWN_OR_INCOMPLETE_PHASE",))
        if phase in {"F1_INDEPENDENT_REVIEW", "F4_INDEPENDENT_REVIEW"} and receipt.independent_review_complete is not True:
            return StagePlan(None, False, closed + ("INDEPENDENT_REVIEW_INCOMPLETE",))
    next_phase = STAGES[len(receipts)] if len(receipts) < len(STAGES) else None
    return StagePlan(next_phase, False, closed)

