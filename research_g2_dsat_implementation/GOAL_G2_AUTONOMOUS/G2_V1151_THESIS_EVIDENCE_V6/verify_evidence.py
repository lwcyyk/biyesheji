"""Read the archived G2 evidence and reconstruct the scoped V6 results."""
import argparse
import base64
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LEDGER = ROOT / "G2_V1149_PARTIAL_LEDGER_V1.json"
V1150 = ROOT / "G2_V1150_NATIVE_CONSOLE_AND_PHYSICAL_SOURCE_RECONCILIATION_V1/readback.actual.json"
INDEX = HERE / "evidence_index.json"
REPORT = HERE / "G2_THESIS_EVIDENCE_V6.md"


def check(condition, label):
    if not condition:
        raise ValueError(label)


def digest(data):
    return sha256(data).hexdigest()


def pinned(path, expected):
    data = path.read_bytes()
    check(digest(data) == expected, str(path))
    return data


def read_ref(row):
    path = Path(row["path"])
    data = pinned(path, row["sha256"])
    check(len(data) == row["bytes"], str(path))
    return data


def document(row):
    return json.loads(read_ref(row))


def same_original(birth, terminal):
    check(birth["pid"] == terminal["pid"], "PID")
    check(int(birth["created"]) == int(terminal["created"]) < int(terminal["exited"]), "FILETIME")


def verify_native(a):
    controls = a["native_V1107_actual_sources_and_capture_shared_clock"]
    normal = document(controls["normal_receipt"])
    cutoff = document(controls["first_cutoff_receipt"])
    late = document(controls["late_cutoff_terminal_receipt"])
    for row in (normal, late):
        same_original(row["child_birth"], row["child_terminal"])
        check(row["exit"] == 0 and row["originals_closed"], "Native fixture terminal")
        check(row["actual_role_source_count"] == 167 and row["all_167_sources_rechecked_after_original_terminal"], "runtime window")
        for stream in row["streams"].values():
            read_ref(stream)
            check(stream["EOF"], "Native raw EOF")
        check(row["formal_native_starts"] == 0, "Native ordinary only")
    check(cutoff["original_process"] == late["child_birth"], "late child")
    check(cutoff["state"] == "UNKNOWN_NO_RETRY" and cutoff["all_source_originals_still_open"], "first cutoff")
    check(cutoff["owner_meter"]["live_handles"] == 202, "cutoff handles")
    manager = normal["manager_budget"]
    check(normal["one_sdk_process_clock"] == manager["clock_reads"] == normal["transport_budget"]["clock_reads"] == 35824, "shared clock")
    check(controls["fixed_SDK_clock_ceiling"] == 40000, "clock ceiling")
    budget = document(a["native_V1100_V1101_current_terminal_and_outer_reservations"]["witness"])
    nonlocal_rows = budget["six_nonlocal_groups_in_current_selected_cap_scenario"]
    check(len(nonlocal_rows) == 6, "six nonlocal groups")
    total = sum(nonlocal_rows.values()) + budget["selected_manager_local_retention_bytes"] + budget["selected_observer_local_retention_bytes"]
    gap = total - budget["historical_B_H_reference_bytes"]
    check(total == budget["selected_joint_retention_bytes"] == 3223958 and gap == 1782166, "joint R7")
    check(budget["formal_actual_overrun"] == "UNKNOWN" and budget["formal_R7_approved"] is None, "R7 scope")
    return {
        "normal_selected_manager_requests": manager["read_requests"] + manager["tail_read_requests"],
        "normal_clock_remaining": 40000 - normal["one_sdk_process_clock"],
        "first_cutoff_live_handles": cutoff["owner_meter"]["live_handles"],
        "conditional_retention_bytes": total, "proof_gap_bytes": gap,
    }


def verify_role_streams(trial, receipts):
    for role, original in trial["roles"].items():
        end = original["original_end"]
        same_original(original["connected"]["birth"], end["terminal"])
        check(end["exit_code"] == 0 and end["original_closed"], role)
        archive = receipts["roles"][role]
        for lane in ("stdout", "stderr"):
            data = base64.b64decode(original["streams"][lane + "_b64"], validate=True)
            saved = archive.get("streams", archive)[lane]
            check(original["streams"][lane + "_EOF"] and read_ref(saved) == data, role + lane)
            if lane == "stdout":
                check(json.loads(data) == original["role_receipt"], role + " receipt")


def read_charges(trial, old, frozen, normal):
    """Extend only disjoint, identified terms of the V1139 branch account."""
    issuer = read_ref(frozen["issuer"]).decode("utf-8")
    borrower = read_ref(frozen["borrower"]).decode("utf-8")
    dependencies = Path(frozen["issuer"]["path"]).with_name("fixture.dependencies.json")
    deps = json.loads(pinned(dependencies, "2539becb7edfc3123ff3e09aff9098baffa5d87814ef0756a63afe6acc28c9db"))
    payload = read_ref(deps["payload"]).decode("utf-8")
    check("available=bytearray(4)" in payload and "used['lease_peeks']+=1" in payload, "lease probe")
    check("read_guard(listeners, IMAGE, 107312" in issuer and 'IMAGE.with_name("python312._pth"), 11' in issuer, "image and pth")
    check("read_source(ABI,34816,ABI_SHA)" in borrower, "borrower ABI")
    check("win.PeekNamedPipe(self.handle, 0)" in borrower, "borrower control peek")
    check("ctypes.byref(available), None)" in issuer, "issuer control peek")
    check(old["issuer"] == trial["issuer"], "R2 issuer")
    for role, counted in old["roles"].items():
        receipt = trial["roles"][role]["role_receipt"]
        prefix = receipt["prefix"]
        check(counted["owner_read_of_loader_file"] == prefix["loader_file_requested"], role)
        check(counted["named_loader_read_requests"] == prefix["named_loader_charge"]["read_bytes"], role)
        check(counted["role_control_pipe_read_requests"] == receipt["control"]["transport_requested_reads"], role)
        check(counted["issuer_control_pipe_read_requests"] == trial["issuer_side_control_counters"][role]["transport_requested_reads"], role)
    selected = sum(sum(row.values()) for row in old["roles"].values())
    selected += old["issuer_runtime_source_body_and_EOF_once"]
    selected += old["additional_manifest_and_carrier_reads"] if normal else old["issuer_ack_read_and_metadata_requests_separate"]
    check(selected == old["selected_R2_read_requests"], "V1139 subtotal")
    extra = {
        "issuer_interpreter_and_profile": 107313 + 12,
        "role_prelude_ABI": 34817 * len(trial["roles"]),
        "issuer_control_single_DWORD": 4 * sum(v["transport_peeks"] for v in trial["issuer_side_control_counters"].values()),
        "role_control_two_DWORD": 8 * sum(v["role_receipt"]["control"]["transport_peeks"] for v in trial["roles"].values()),
    }
    for role in trial["serial_windows"]:
        receipt = trial["roles"][role]["role_receipt"]
        edge = receipt["prefix"]["authenticated_edge"]
        if role == "W":
            images, account = receipt["image_proof"], receipt["W_transport"]
        else:
            images, account = edge["image_proof"], edge["named_lease_account"]
        counted = old["roles"][role]
        check(counted["role_grant_startup_and_final_body_requests"] == account["grant_body_requests"], role)
        check(counted["role_grant_startup_and_final_metadata_requests"] == account["grant_metadata_requests"], role)
        check(counted["role_serial_lease_reply_body_requests"] == account["source_reads"], role)
        check(counted["issuer_serial_lease_request_body_requests"] == trial["serial_windows"][role]["channel"]["read_requested"], role)
        check(images["all_leases_closed"] and len(images["matched"]) == 17, role + " leases")
        extra[role + "_serial_image_metadata"] = images["named_native_metadata_requests"]
        extra[role + "_lease_available_DWORD"] = 4 * account["lease_peeks"]
    if normal:
        worker_source = read_ref(frozen["W_entry"]).decode("utf-8")
        check("win.PeekNamedPipe(self.handle, 0)" in worker_source, "W control peek")
        w = trial["W_workload"]
        worker = trial["roles"]["W"]["role_receipt"]
        check(worker["W_prelude_ABI_read_requests"] == 34817 and w == worker["workload"], "W receipts")
        seeded = worker["prefix"]["named_loader_charge"]["read_bytes"]
        check(seeded == old["roles"]["W"]["named_loader_read_requests"] == 228002, "W loader alias")
        extra["W_source_meter_minus_seeded_loader"] = w["source_meter"]["read_bytes"] - seeded
        extra["W_locked_inputs_and_helper"] = w["additional_locked_input_requested_bytes"]
        check('stream.read(witness["bytes"]+1)' in issuer, "issuer witness read")
        extra["issuer_separate_postrun_witness_read"] = w["witness"]["bytes"] + 1
    return {
        "V1139_bytes": selected, "named_additions_bytes": extra,
        "selected_requests_bytes": selected + sum(extra.values()),
        "issuer_serial_peek_calls_unpriced": sum(row["channel"]["peeks"] for row in trial["serial_windows"].values()),
        "scope": "Source-derived selected requests. CPython 3.14 serial peeks and remaining implicit operations outside this subtotal. The original short-ACK row retains its V1139 tariff.",
    }


def verify_witness(trial):
    w = trial["W_workload"]
    raw = read_ref(w["witness"])
    where = Path(w["witness"]["path"]).parent
    rows = [json.loads(line) for line in raw.splitlines()]
    ids = [row["variant_id"] for row in rows]
    check(ids == w["variants"] and len(set(ids)) == len(ids) == 20, "W ordered variants")
    check(len({row["result"]["test_id"] for row in rows}) == 14, "W templates")
    inventory = {}
    variants = []
    failures = []
    for row in rows:
        name = row["variant_id"]
        result, witness = row["result"], row["witness"]
        check(result["variant_id"] == witness["variant_id"] == name, "variant join")
        check(result["status"] == "PASS" and witness["observation_complete"], name)
        check(result["original28_and54"] == "NOT_RUN" and not result["physical_durability_proved"], "W scope")
        events = witness["events"]
        check([e["seq"] for e in events] == list(range(1, len(events) + 1)), name + " sequence")
        counts = Counter(e["event"] for e in events)
        directory = where / name.replace("/", "__")
        charges = witness["output_charges"]
        check(directory.is_dir() and {p.name for p in directory.iterdir()} == set(charges), name + " inventory")
        for leaf, charged in charges.items():
            path = directory / leaf
            body = path.read_bytes()
            rel = path.relative_to(where).as_posix()
            inventory[rel] = {"bytes": len(body), "sha256": digest(body), "charged_bytes": charged}
            if not result["protocols"][leaf]:
                reasons = [e["event"] for e in events if e.get("artifact") == leaf and
                           e["event"] in ("WRITE_ADMISSION_REFUSED", "FSYNC_REFUSED_BEFORE_NATIVE")]
                check(len(reasons) == 1, rel)
                failures.append([rel, reasons[0], charged, len(body)])
            else:
                check(charged == len(body), rel)
        variants.append({"id": name, "fault_events": counts["INJECTED_FAILURE"],
                         "callback_events": counts["SYNTHETIC_CALLBACK"], "events": len(events)})
    check(sum(r["events"] for r in variants) == w["budget"]["milestones"] == 1121, "W milestones")
    check(sum(r["fault_events"] for r in variants) == w["budget"]["faults"] == 37, "W events")
    check(sum(r["callback_events"] for r in variants) == w["budget"]["callbacks"] == 66, "W callbacks")
    check(len(inventory) == 76 and len(failures) == 4, "W output count")
    charged = sum(r["charged_bytes"] for r in inventory.values()) + len(raw)
    retained = sum(r["bytes"] for r in inventory.values()) + len(raw)
    check(charged == w["budget"]["payload"] == 182121 and retained == 179745, "W payload")
    check(sorted((r[1], r[2], r[3]) for r in failures) == sorted([
        ("WRITE_ADMISSION_REFUSED", 2360, 0), ("WRITE_ADMISSION_REFUSED", 16, 0),
        ("FSYNC_REFUSED_BEFORE_NATIVE", 2360, 2360), ("FSYNC_REFUSED_BEFORE_NATIVE", 870, 870)]), "failure classification")
    return {"witness": w["witness"], "variants": variants, "charged": charged,
            "present_bytes": retained, "failed_protocols": failures, "observed_files": inventory}


def verify_r56(a):
    basis = document(a["r56_V1139_current_ordinary_per_branch_R2_read_attribution"]["receipt"])
    refs = basis["source_evidence"]
    normal = document(refs["V1136_actual"])
    failure = document(refs["V1130_actual"])
    passed = document(refs["V1137_readback"])
    refused = document(refs["V1131_first_failure"])
    verify_role_streams(normal, passed)
    verify_role_streams(failure, refused)
    check(set(normal["roles"]) == {"ROOT", "H", "L", "W"} and set(failure["roles"]) == {"ROOT", "H"}, "branch scope")
    check(refused["original_R56_release_state"] == "UNKNOWN_NO_RETRY" and refused["actual_downstream_starts"] == {"L": 0, "W": 0}, "H refusal")
    check(refused["bytes_observed_before_original_reply_close"] == 11, "H short release")
    check(normal["manifest_pair"]["root_readback"]["approved"] is False, "unsigned fixture")
    check(normal["full_source_window"]["runtime_sources_until_all_terminals"] == 106, "source window")
    check(sum(len(row["retirements"]) for row in normal["serial_windows"].values()) == 51, "retirements")
    abi = document(a["r47_V1086_protected_R997_same_attempt_ordinary_refusal"]["peek_abi"])
    check(abi["ABI"]["selected_metadata_request_bytes_per_call"] == 8, "CPython 3.12 control")
    good = document(passed["source_evidence"]["fixture.frozen.json"])
    bad = document(next(r for r in refused["sources"] if Path(r["path"]).name == "fixture.frozen.json"))
    return {
        "W": verify_witness(normal),
        "normal": read_charges(normal, basis["normal_V1136"], good, True),
        "first_failure": read_charges(failure, basis["first_failure_V1130"], bad, False),
    }


def verify_t20(a):
    join = a["r47_V1070_V1071_r997_same_clock_original_marker_closure"]
    record = document(join["raw_evidence"]["V1071"])
    outputs = {}
    for name, verdict in record["ordinary_cases"].items():
        refs = {Path(r["path"]).name: r for r in record["sources"] if Path(r["path"]).parent.name == name}
        model = document(refs["fixture.actual.json"])
        terminal = document(refs["fixture.terminal.actual.json"])
        same_original(terminal["birth"], terminal["terminal"])
        check(terminal["same_original_handle"] and terminal["original_close_returned"], name)
        check(terminal["exit_code"] == verdict["original_exit"] and terminal["birth"]["pid"] == verdict["original_supervisor_pid"], name)
        check(terminal["supervisor_source_sha256"] == record["supervisor_sha256"], "R997")
        for lane in ("stdout", "stderr"):
            read_ref(terminal[lane])
            check(terminal[lane + "_EOF"], name + lane)
        full = document(model["full_witness"])
        check(model["original_R47_starts"] == 0 and model["variant_count"] == len(full["variants"]) == 54, name)
        tests = list(dict.fromkeys(v["test_id"] for v in full["variants"]))
        check(tests == model["exact_ordered_tests"] and len(tests) == 28 and len(model["files"]) == 8, name)
        check(len({(v["test_id"], v["variant"]) for v in full["variants"]}) == 54, "R47 variant identities")
        phases = {}
        for variant, expected, status, durability in (
            ("V01", [0, 34, 471, 0], "PREWRITE_REJECTED", False),
            ("V02", [0, 38, 415, 0], "PERSISTENCE_UNCERTAIN", "UNKNOWN"),
        ):
            previous = None
            seen = []
            for phase in ("SETUP", "PRIMARY", "RECOVERY", "CLEANUP"):
                leaf = f"T20_{variant}_{phase}.json"
                file = model["files"][leaf]
                raw = read_ref(file)
                item = json.loads(raw)
                seal = full["T20_phase_seals"]["files"][leaf]
                check(seal["sha256"] == digest(raw) and seal["bytes"] == len(raw) and seal["observer_complete"], leaf)
                check(item["previous_phase_file_sha256"] == previous, leaf + " chain")
                check(item["variant_id"] == "R40-PC-T20/" + variant and item["phase"] == phase, leaf)
                check(item["observer_complete"] and item["entries_without_event"] == 0, leaf)
                count = len(item["event_rows"])
                check(count == item["adapter_entries"] == item["admitted"] == file["events"], leaf)
                check(item["event_index_after"] - item["event_index_before"] == count, leaf)
                facts = item["facts"]
                if phase == "PRIMARY":
                    original = facts["original_result"]
                    check(original["checkpoint_attempt"]["io_state"] == status and original["RESULT_DURABLE"] == durability, leaf)
                if phase == "RECOVERY":
                    check(facts["original_result_durable"] == durability and not facts["finalize_full_acceptance"], leaf)
                if phase == "CLEANUP":
                    check(facts["fixture_cleanup_returned"], leaf)
                previous = digest(raw)
                seen.append(count)
            check(seen == expected, variant)
            phases[variant] = {"events": seen, "initial_io_state": status,
                               "original_durability_after_recovery": durability, "cleanup_digest": previous}
        outputs[name] = {"terminal": refs["fixture.terminal.actual.json"], "model": refs["fixture.actual.json"],
                         "verdict": verdict["verdict"], "phases": phases}
    check(outputs["first_failure"]["verdict"] == "UNKNOWN_NO_RETRY", "short write preserved")
    check(outputs["normal"]["verdict"] == "OBSERVED_ARCHIVE_AND_MARKER_CLOSE_BEFORE_DUE", "normal archive")
    check(outputs["normal"]["phases"] == outputs["first_failure"]["phases"], "same model phase chains")
    short = record["ordinary_cases"]["first_failure"]
    check((short["short_requested"], short["short_retained"]) == (18061, 512), "final short write")
    return outputs


def verify_capture(a):
    old = document(a["r47_V1143_real_pipe_late_eof_R8_counterexample"]["receipt"])["late_eof"]
    new = document(a["r47_V1145_V1146_candidate_absolute_capture_gate"]["receipt"])["late_eof"]
    check(old["pending_observed_after_deadline"] and old["capture_EOF"] and old["collect_returned_without_error"], "V1143")
    check(new["first_snapshot"]["read_pending"] and not new["terminal_snapshot"]["EOF"], "V1146")
    check(new["first_refusal"] == "V1145_STREAM_PENDING_AT_CUTOFF" and new["late_refusal"] == "V1145_EOF_AFTER_CUTOFF", "V1146 refusals")
    for row, key, offset in ((old, "deadline_ns", 90199100), (new, "cutoff_ns", 87713800)):
        check(row["timestamps"]["native_read_entered_ns"] < row[key], "pre-cutoff request")
        check(row["timestamps"]["native_read_returned_ns"] - row[key] == offset, "late read")
    fixture = document(a["r47_V1148_original_process_normal_and_late_capture_custody"]["fixture_receipt"])
    cases = {mode: document(row) for mode, row in fixture["cases"].items()}
    check(fixture["Driver_starts"] == 0 and set(cases) == {"normal", "late"}, "no Driver")
    for mode, case in cases.items():
        same_original(case["birth"], case["terminal"])
        check(case["terminal"]["same_original_handle"] and case["exit"] == 0 and case["original_handles_closed"], mode)
        check((case["last_close_observed_ns"] < case["tail_cutoff_ns"]) == (mode == "normal"), mode)
        for lane in ("stdout", "stderr"):
            stream = case["streams"][lane]
            check(read_ref(stream) == ("r47-" + lane).encode("ascii"), lane)
            check(stream["actual_pipe_EOF_observed"] and stream["timely_EOF"] == (mode == "normal"), lane)
            check((stream["eof_observed_ns"] < case["tail_cutoff_ns"]) == stream["timely_EOF"], lane)
    late = cases["late"]
    first = document(late["first_cutoff"])
    check(first["state"] == "UNKNOWN_NO_RETRY" and first["birth"] == late["birth"], "first status")
    check(first["retained_original_handles"] == late["handle_owner_transfer"]["finisher_after_transfer"]["live_handles"] == 4, "retained")
    for lane, row in first["streams"].items():
        check(row["read_pending"] and not row["EOF"] and read_ref(row) == read_ref(late["streams"][lane]), lane)
    finisher = late["independent_finisher_meter"]
    check(finisher["live_handles"] == finisher["process_starts"] == 0, "late ownership")
    check((finisher["tail_calls"], finisher["tail_read_requests"]) == (10, 40), "late budget")
    return {"normal_last_close_margin_ns": cases["normal"]["tail_cutoff_ns"] - cases["normal"]["last_close_observed_ns"],
            "late_EOF_offsets_ns": {k: v["eof_observed_ns"] - late["tail_cutoff_ns"] for k, v in late["streams"].items()},
            "late_close_offset_ns": late["last_close_observed_ns"] - late["tail_cutoff_ns"],
            "first_state": first["state"], "late_finisher_calls": finisher["tail_calls"]}


def reconstruct():
    ledger = json.loads(pinned(LEDGER, "c2617a5870e7424da7a8e556223e0358b6a322fb86e0903217144a0dc6c7beaa"))
    check(ledger["state"] == "COMMITTED", "V1149")
    a = document(ledger["acceptance"])
    check(a["formal_native_starts"] == 0 and a["formal_native_remaining"] == 1, "formal quota")
    check(a["formal_R56"] == a["formal_28_54"] == "NOT_RUN", "regressions")
    check(not a["formal_dispatch_allowed"] and not a["goal_complete"], "scope")
    check(a["formal_approved_resources"] == {f"R{i}": None for i in range(1, 9)}, "R1 through R8")
    files = json.loads(pinned(V1150, "7cbd4e06331d71eb8f55b92903cbce42de30772702466e9ca3eaf5a98ef0bdfd"))
    old, new = document(files["original_unapproved_plan"]), document(files["draft"])
    check(set(new) == set(old) and [key for key in new if old[key] != new[key]] == ["admin_console"], "draft change")
    check(new["admin_console"]["pid"] == files["observed_console_pid_birth"]["Id"]
          and new["admin_console"]["created"] == files["observed_console_pid_birth"]["Created"], "console binding")
    check(not new["dispatch_enabled"] and new["formal_approved_resources"] == a["formal_approved_resources"], "draft scope")
    check(len({row["identity"] for row in files["distinct_source_files"]}) == 194 and files["ordinary_read_handles_closed"], "readback set")
    check(files["R47_V1112"]["custodian_close"] == "UNKNOWN", "historical custody")
    return {"schema": "g2-thesis-evidence-v6/1", "anchor": ledger["acceptance"],
            "Native": verify_native(a), "R56": verify_r56(a), "T20": verify_t20(a),
            "R47_capture": verify_capture(a), "formal_G2_complete": False, "new_experiment_starts": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-index", action="store_true")
    args = parser.parse_args()
    data = reconstruct()
    data["paper_sha256"] = digest(REPORT.read_bytes())
    data["verifier_sha256"] = digest(Path(__file__).read_bytes())
    encoded = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if args.write_index:
        with INDEX.open("xb") as stream:
            check(stream.write(encoded) == len(encoded), "index short write")
    check(INDEX.read_bytes() == encoded, "index mismatch")
    print(json.dumps({"state": "VERIFIED_SCOPED_V6", "native": data["Native"],
                      "R56_requests": [data["R56"][branch]["selected_requests_bytes"]
                                       for branch in ("normal", "first_failure")],
                      "R47_capture": data["R47_capture"], "formal_G2_complete": False}))


if __name__ == "__main__":
    main()
