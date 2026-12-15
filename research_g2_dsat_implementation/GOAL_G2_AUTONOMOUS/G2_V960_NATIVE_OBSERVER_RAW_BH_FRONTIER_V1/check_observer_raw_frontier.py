"""Exercise the published observer's stderr retention on ordinary fixture files."""

import ast
import io
import json
import os
import tempfile
import threading
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def read_pinned(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, f"fixture input changed: {path}")
    return raw


here = Path(__file__).parent
source = Path(r"D:\G2-CC02-FormalHostCode-V1\g2_native_live_observer_v891.py")
source_hash = "c6f5b2d2826eabbe072d891ec25cb6025180fcc3a9dbc5271cb7fed2f3fe641b"
tree = ast.parse(read_pinned(source, source_hash), filename=str(source))
classes = {item.name: item for item in tree.body if isinstance(item, ast.ClassDef)}
observer = classes["LiveIssuerObservation"]
birth = next(item for item in observer.body if isinstance(item, ast.FunctionDef) and item.name == "start_birth")
call = next(
    item for item in ast.walk(birth)
    if isinstance(item, ast.Call) and isinstance(item.func, ast.Name) and item.func.id == "EventCapture"
    and isinstance(item.args[1], ast.Name) and item.args[1].id == "perr"
)
stderr_cap = ast.literal_eval(call.args[2])
archive = next(item for item in observer.body if isinstance(item, ast.FunctionDef) and item.name == "archive_raw")
isolated = ast.Module(body=[classes["EventCapture"], classes["R7ObserverReservation"], archive], type_ignores=[])
scope = {"os": os, "threading": threading, "require": require, "sha256": sha256}
exec(compile(isolated, str(source), "exec"), scope)

prior = here.parent / "G2_V950_NATIVE_DOCUMENT_WIDTH_EVIDENCE_V1" / "document_width_evidence.unapproved.json"
prior_sha = "3cc011b0cdaaa9c4172bec681c705bc5156051da949b346de9c212f0200fcccf"
previous = json.loads(read_pinned(prior, prior_sha))
reference = previous["formal_budget_formula"]["B_H_reference_bytes"]
selected = previous["conditional_fixture_width_example"]["selected_coexistence_bytes"]
frontier = reference - selected
require(0 < frontier < stderr_cap, "frontier no longer inside published local stream cap")


def check_width(directory, width):
    raw = b"E" * width
    stream = io.BytesIO(raw)
    events = []
    meter = SimpleNamespace(
        creation=lambda kind: events.append(["creation", kind]),
        charge=lambda reason, **charge: events.append([reason, charge]),
        hold=lambda: events.append(["hold"]),
        released=lambda: events.append(["released"]),
        retained=[],
    )
    api = SimpleNamespace(read=lambda handle, count, *, tail: handle.read(count), budget=meter)
    capture = scope["EventCapture"](api, stream, stderr_cap)
    capture.drain()
    target = directory / str(width) / "observer.issuer.stderr.raw"
    target.parent.mkdir()
    if width > stderr_cap:
        require(capture.issue["message"] == "OBSERVER_RAW_CAPACITY" and not target.exists(), "stream cap")
        return {"input_bytes": width, "archive_created": False, "issue": capture.issue}

    require(capture.eof and capture.issue is None and capture.raw == raw, "capture or EOF")
    local_r7 = scope["R7ObserverReservation"](65536 + stderr_cap)
    context = SimpleNamespace(observer_retention=local_r7, api=api, python_file_calls=0)
    stored = scope["archive_raw"](context, target, bytes(capture.raw))
    require(stored["bytes"] == width and stored["sha256"] == sha256(raw).hexdigest(), "archive receipt")
    require(target.read_bytes() == raw and not meter.retained and context.python_file_calls == 4, "archive readback")
    require(local_r7.snapshot()["normal_reserved"] == width, "ordinary reservation")
    require(events[1][1]["write"] == width and events[-1] == ["released"], "write request and close")
    return {
        "input_bytes": width, "archive_created": True, "capture_EOF": True,
        "original_archive_close_returned": True, "readback_equal": True,
        "archive_sha256": stored["sha256"], "write_requested_bytes": width,
        "conditional_combined_bytes": selected + width,
        "conditional_remaining_bytes": reference - selected - width,
    }


with tempfile.TemporaryDirectory(prefix="ordinary_fixture_", dir=here) as temporary:
    root = Path(temporary)
    cases = [check_width(root, width) for width in (frontier, frontier + 1, stderr_cap, stderr_cap + 1)]

require([case["conditional_remaining_bytes"] for case in cases[:3]] == [0, -1, -5403], "budget frontier")
record = {
    "schema": "g2-v960-native-observer-raw-BH-frontier/1",
    "state": "PUBLISHED_COMPONENT_ARCHIVE_PASS_FORMAL_BH_OPEN",
    "observer": {"path": str(source), "sha256": source_hash},
    "prior_conditional_account": {"path": str(prior), "sha256": prior_sha},
    "B_H_reference_bytes": reference, "prior_selected_bytes": selected,
    "added_distinct_output": "observer.issuer.stderr.raw",
    "different_prior_outputs": ["issuer.entry.stderr.raw", "management.observer.stderr.raw", "outer_stderr.raw"],
    "published_local_capture_cap_bytes": stderr_cap,
    "ordinary_component_cases": cases,
    "decision": "Require this distinct body in the joined normal/first-failure physical-retention account, or prove a tighter coexistence bound.",
    "formal_scope": "Other issuer stream, manager documents, checkpoints and remaining first-failure costs are unpriced here.",
    "actual_formal_overrun": "UNKNOWN", "formal_native_starts": 0, "formal_native_remaining": 1,
    "role_starts": 0, "protected_writes": 0, "automatic_retries": 0,
}
with (here / "observer_raw_BH_frontier.actual.json").open("x", encoding="utf-8", newline="\n") as output:
    json.dump(record, output, ensure_ascii=False, indent=2)
    output.write("\n")
print(json.dumps({"state": record["state"], "frontier": frontier, "stderr_cap": stderr_cap}))
