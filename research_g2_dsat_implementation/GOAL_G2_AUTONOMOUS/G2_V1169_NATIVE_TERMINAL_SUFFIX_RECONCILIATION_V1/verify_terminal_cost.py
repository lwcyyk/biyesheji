"""Reprice the terminal error suffix using the published serializer and inert in-memory sinks."""
import argparse
import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULT = HERE / "terminal_suffix.actual.json"


def check(condition, issue):
    if not condition:
        raise ValueError(issue)


def read(row):
    path = Path(row["path"])
    body = path.read_bytes()
    check(len(body) == row["bytes"] and sha256(body).hexdigest() == row["sha256"], path.name)
    return body


def doc(row):
    return json.loads(read(row))


def source_assumptions(raw):
    tree = ast.parse(raw)
    funcs = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    run = funcs["run_positive_manager"]
    start, = [i for i, node in enumerate(run.body) if isinstance(node, ast.Assign)
              and ast.unparse(node.targets[0]) == "finalization_issue"]
    terminal = run.body[start:]
    check([type(n) for n in terminal] == [ast.Assign, ast.Try, ast.Expr, ast.Return], "terminal shape")
    records = [n for n in ast.walk(run) if isinstance(n, ast.Call) and ast.unparse(n.func) == "record"
               and "management.result.json" in ast.unparse(n.args[0])]
    check(len(records) == 1, "result writer")
    returns = [n for n in ast.walk(run) if isinstance(n, ast.Return) and isinstance(n.value, ast.Call)
               and ast.unparse(n.value.func) == "retained_report"]
    later = [n for n in returns if n.lineno > records[0].lineno]
    earlier = [n for n in returns if n.lineno < records[0].lineno]
    check(len(later) == 1 and len(earlier) == 8, "retention sites")
    check(all(isinstance(n.value.args[0], ast.Constant) for n in earlier), "earlier reasons")
    check(ast.unparse(later[0].value.args[0]) == "finalization_issue", "suffix reason")
    fields = ast.unparse(later[0].value.args[1])
    check(fields == "{'formal_native_starts': formal_starts, 'error_kind': error_kind, 'native_error': native_error}",
          "bounded final error fields")
    check("0 <= native_error <= 4294967295" in ast.unparse(terminal[1]), "unsigned error")
    check("formal_starts not in (0, 1)" in ast.unparse(terminal[1]), "start sanitization")
    check("range(0, len(raw), 8192)" in ast.unparse(funcs["persist_manager_file"]), "write width")
    check("len(raw) <= 512 * 1024" in ast.unparse(funcs["record"]), "serializer cap")
    check("threading.Event().wait()" in ast.unparse(funcs["retained_report"]), "uncertain state")
    return funcs, terminal, {"earlier_retention_return_lines": sorted(n.lineno for n in earlier),
                             "result_writer_line": records[0].lineno, "later_retention_line": later[0].lineno}


def case(funcs, terminal, stage, count, error):
    # Extract the final branch and formatter only. No control API or role entry is imported.
    test = ast.parse("def test(result, control_guard, directory_created):\n    pass").body[0]
    test.body = terminal
    body = ast.Module(body=[funcs["record"], funcs["retained_report"], test], type_ignores=[])
    source = compile(ast.fix_missing_locations(body), "<V1058-finalization-only>", "exec")
    observed, frames, waits = [], [], []

    def persist(path, data, *, report_identity):
        check(report_identity, "identity query")
        observed.append((path.name, data))
        if stage == "result" and path.name == "management.result.json":
            raise error
        return {"identity": "fixture"}

    def close(*, tail):
        check(tail and stage == "guard", "guard path")
        raise error

    def emit(line, *, flush):
        check(flush, "report flush")
        frames.append(line)

    env = {"require": check, "DIRECTORY": Path("MEMORY_ONLY"), "persist_manager_file": persist,
           "threading": SimpleNamespace(Event=lambda: SimpleNamespace(wait=lambda: waits.append(True))),
           "sha256": sha256, "json": json, "print": emit}
    exec(source, env)
    env["test"]({"formal_native_starts": count}, SimpleNamespace(close=close), True)
    check([p for p, _ in observed] == ["management.result.json", "management.unknown.json"], "writer order")
    check(waits == [True] and len(frames) == 1, "retained suffix")
    raw = observed[1][1]
    decoded = json.loads(raw)
    check(decoded["state"] == "UNKNOWN_RETAINED_NO_RETRY" and decoded["automatic_retries"] == 0, "uncertain")
    check(decoded["formal_native_starts"] == decoded["extra"]["formal_native_starts"], "start count")
    reason = ("MANAGEMENT_FINAL_GUARD_CLOSE_UNCONFIRMED" if stage == "guard"
              else "MANAGEMENT_FINAL_RECORD_UNCONFIRMED")
    check(decoded["reason"] == reason and json.loads(frames[0])["reason"] == reason, "error origin")
    return {"file_bytes": len(raw), "extra": decoded["extra"], "reason": reason,
            "stdout_bytes_including_CRLF": len(frames[0].encode("ascii")) + 2}


def reconstruct():
    ledger_path = ROOT / "G2_V1167_PARTIAL_LEDGER_V1.json"
    raw = ledger_path.read_bytes()
    check(sha256(raw).hexdigest() == "753464932edd6101c7b1554b092de465b92a3a12344382a9e64b179a2f715dc1", "V1167")
    ledger = json.loads(raw)
    accepted = doc(ledger["acceptance"])
    route_ref = accepted["native_V1150_current_console_draft_and_ordinary_source_window"]["source_route"]
    selected = doc(route_ref)["selected_components"]
    manager = selected["PositiveManager"]
    check(manager["sha256"] == "2fd57eb9daad900beb01853f53e9ca61d712fde8043d3b2f67f2a114a3ad95ef", "manager")
    funcs, terminal, sites = source_assumptions(read(manager))
    clock_ref = accepted["native_V1160_selected_manager_registration_and_activation_clock"]["receipt"]
    prior = doc(clock_ref)
    cap_ref = accepted["native_V1094_result_and_UNKNOWN_cap_coexistence"]["evidence"]
    slots = doc(cap_ref)["slots"]
    result_cap = slots["management.result.json"]
    unknown_cap = slots["management.unknown.json"]
    check(result_cap == unknown_cap == 524288, "equal declared slots")
    binder_ref = accepted["native_V1100_V1101_current_terminal_and_outer_reservations"]["controls"]
    gate = doc(binder_ref)
    check(sum(slots.values()) == gate["selected_R7_manager"], "reservation")
    check(gate["controls"]["selected_manager_unknown_short"] == "LATE_PLAN_MANAGER_UNKNOWN_RECEIPT_RESERVE",
          "existing reservation gate")
    # The longest unsigned 32-bit textual width is ten decimal digits.
    # The remaining exception categories always carry a null native error.
    failures = [RuntimeError("inert"), ValueError("inert"), OSError("inert")]
    for number in (0, 9, 10, 999999999, 1000000000, 4294967295, 4294967296, -1):
        error = OSError("inert")
        error.winerror = number
        failures.append(error)
    cases = {}
    for stage in ("result", "guard"):
        rows = [case(funcs, terminal, stage, count, err) for count in (0, 1, None)
                for err in failures]
        cases[stage] = {"test_shapes": len(rows), "max_file": max(rows, key=lambda r: r["file_bytes"]),
                        "distinct_file_widths": sorted({r["file_bytes"] for r in rows})}
    maximum = max(item["max_file"]["file_bytes"] for item in cases.values())
    check(maximum <= 8192, "one chunk")
    combined = max(unknown_cap, result_cap + maximum)
    fixed = sum(prior["source_derived_and_measured_clock_rows"].values())
    check(fixed == 38400, "base clock")
    revised = {}
    for key in ("guard_close_failure_no_package", "guard_close_failure_and_full_unknown_cap"):
        previous = prior["cases"][key]
        check(previous["additional_unknown_file_charges"] == 72, "previous cap")
        other = previous["fixed_clock_sum_before_polls"] - 72
        before_poll = other + 8 + 1
        boundary = (40000 - before_poll) // 6
        revised[key] = {"before_registration_polls": before_poll, "equal_poll_boundary": boundary,
                        "at_boundary_remaining": 40000 - before_poll - boundary * 6,
                        "one_more_each_remaining": 40000 - before_poll - (boundary + 1) * 6,
                        "old_gap_at_256": -previous["remaining_for_additional_clocks_after_256_each"],
                        "revised_gap_at_256": before_poll + 256 * 6 - 40000}
    return {
        "schema": "g2-v1169-terminal-suffix-width-and-clock/1",
        "state": "V1058_FINAL_ERROR_SHAPE_RECONCILED_AT_EXISTING_RESERVATION",
        "evidence": {"V1167": ledger["acceptance"], "route": route_ref, "manager": manager,
                     "clock": clock_ref, "slots": cap_ref, "protected_reservation_control": binder_ref},
        "return_sites": sites, "serialized_memory_controls": cases,
        "max_terminal_error_body_bytes": maximum, "terminal_error_chunks_at_8192": 1,
        "selected_suffix_clock_charges": 9, "replaced_clock_charges": 72, "scenarios": revised,
        "selected_two_file_bytes": combined,
        "selected_manager_conditional_bytes_with_other_six_slots": sum(slots.values()) - result_cap - unknown_cap + combined,
        "current_manager_gate_reservation_bytes": gate["selected_R7_manager"],
        "current_joint_gate_scenario_bytes": gate["selected_conditional_joint_R7_bytes"],
        "scope": "The eight earlier retained branches precede the sole result writer. After it, only the compact error suffix can coexist with the result. Isolated serializer and conditional clock accounting only. The protected reservation rules still apply, and no role, real approval or file writer was invoked.",
        "formal_native_starts": 0, "formal_native_remaining": 1, "formal_dispatch_allowed": False,
        "formal_actual_overrun": "UNKNOWN", "protected_writes": 0, "role_starts": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true")
    args = parser.parse_args()
    record = reconstruct()
    raw = (json.dumps(record, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    if args.archive:
        with RESULT.open("xb") as f:
            check(f.write(raw) == len(raw), "short readback record")
    check(RESULT.read_bytes() == raw, "readback mismatch")
    print(json.dumps({"result_sha256": sha256(raw).hexdigest(), "max_bytes": record["max_terminal_error_body_bytes"],
                      "scenarios": record["scenarios"]}))


if __name__ == "__main__":
    main()
