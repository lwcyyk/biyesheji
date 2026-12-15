"""Reconcile selected clock and I/O terms without invoking a validation role."""

import argparse
import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUTPUT = HERE / "selected_registration_and_capture.actual.json"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(row):
    path = Path(row["path"])
    body = path.read_bytes()
    check(len(body) == row["bytes"] and sha256(body).hexdigest() == row["sha256"], path.name)
    return body


def pinned(name, expected):
    path = ROOT / name
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == expected, name)
    return {"path": str(path), "sha256": expected, "bytes": len(raw)}


def doc(row):
    return json.loads(read(row))


def definitions(ref):
    tree = ast.parse(read(ref), filename=ref["path"])
    functions = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            functions[node.name] = node
        elif isinstance(node, ast.ClassDef):
            for member in node.body:
                if isinstance(member, ast.FunctionDef):
                    functions[node.name + "." + member.name] = member
    return functions


def call_count(function, name):
    return sum(isinstance(n, ast.Call) and ast.unparse(n.func) == name for n in ast.walk(function))


def inputs():
    ledger = pinned("G2_V1159_PARTIAL_LEDGER_V1.json",
                    "23cd574ecaa0263f640a8fb7004c5e7881fe7622214500e4db2febfe7ac3e0e0")
    current = doc(ledger)
    check(current["state"] == "COMMITTED" and current["revision"] == "V1159", "anchor")
    accepted = doc(current["acceptance"])
    sources = accepted["native_V1150_current_console_draft_and_ordinary_source_window"]
    measured = accepted["native_V1157_V1158_source_window_and_registration_clock"]
    preceding = accepted["native_V1055_to_V1062_shared_clock_successor_and_budget"]["raw_evidence"]
    closing = accepted["native_V1022_to_V1029_manager_capture_rebind_and_budget"]["raw_evidence"]
    refs = {"ledger": ledger, "measured": measured["actual_fixture"], "account": measured["evidence"],
            "draft": sources["unapproved_base"], "route": sources["source_route"],
            "work": preceding["V1056"], "tail": closing["V1023"], "width": closing["V1025"],
            "frames": pinned("G2_V767_NATIVE_CURRENT_AUTHORITY_FRAME_ACCOUNT_V1/authority_frames.actual.json",
                             "556b38836317925e31f391d2174e8c7326f85a19cd148d1ffa1a0dc366c2159e")}
    records = {name: doc(row) for name, row in refs.items()}
    check(not records["draft"]["dispatch_enabled"] and not accepted["formal_dispatch_allowed"], "scope")
    check(accepted["formal_approved_resources"] == {f"R{i}": None for i in range(1, 9)}, "approval")
    return refs, records


def published_terms(records):
    roles = records["route"]["selected_components"]
    for name, row in records["account"]["current_components"].items():
        check(row["sha256"] == roles[name]["sha256"], name)
    manager = definitions(roles["PositiveManager"])
    sdk = definitions(roles["WindowsHostSDK"])
    channel = definitions(roles["AuthorityReferenceChannel"])
    registration = definitions(roles["AuthorityRegistration"])
    entry = definitions(roles["ManagerAuthorityEntry"])
    endpoint = definitions(roles["ObserverAuthorityEndpoint"])
    activation = definitions(roles["ManagerActivationReceiver"])
    startup = definitions(roles["StartupPeerLane"])
    for basis in ("work", "tail"):
        older = next(item for item in records[basis]["sources"] if "management_host." in item["path"])
        previous = definitions(older)
        for name in ("pin_source", "pin_bootstrap_inputs", "pinned_bootstrap_original", "recheck",
                     "pin_runtime_sources", "recheck_runtime_sources", "persist_manager_file",
                     "verify_original_authority", "register_original_observer", "register_issuer_witness"):
            check(ast.dump(manager[name]) == ast.dump(previous[name]), name)
    for name in ("register_original_observer", "register_issuer_witness"):
        check(call_count(manager[name], "sdk.moment_ns") == 2, "wrapper deadlines")
        check(call_count(manager[name], "verify_original_authority") == 1, "original recheck")
    check(call_count(manager["verify_original_authority"], "api.budget.charge") == 2, "peer charges")
    check(call_count(manager["verify_original_authority"], "api.fingerprint") == 1, "peer identity")
    check(call_count(manager["verify_original_authority"], "api.token") == 1, "peer token")
    check(call_count(sdk["Win32.fingerprint"], "self.budget.charge") == 3, "identity cost")
    check(call_count(sdk["Budget.charge"], "moment_ns") == 1, "SDK clock")
    check(call_count(sdk["Win32.token"], "info") == 6, "token fields")
    check(call_count(sdk["OwnedHandle.close"], "self.api.budget.charge") == 1, "close accounting")
    check(call_count(registration["AuthorityRegistrationClient.__call__"], "verify_original") == 1, "first registration")
    check(call_count(registration["AuthorityRegistrationClient.register_issuer"], "verify_original") == 2, "second registration")
    check(call_count(channel["AuthorityReferenceChannel.exchange"], "self.verify_endpoint") == 2, "channel checks")
    check(call_count(channel["AuthorityReferenceChannel.exchange"], "self.check_time") == 3, "channel deadlines")
    check(call_count(entry["ManagerAuthorityEntry.run_once"], "self.sdk.moment_ns") == 1, "entry time")
    check(call_count(endpoint["ObserverAuthorityEndpoint.connect"], "self.sdk.moment_ns") == 2, "connect time")
    check(call_count(endpoint["verify_original_peer"], "api.budget.charge") == 2, "connect checks")
    activate = activation["ManagerActivationReceiver.run_once"]
    check(call_count(activate, "self.sdk.moment_ns") == 1 and
          call_count(activate, "self.sdk.verified_admin") == 1, "activation host")
    check(call_count(activate, "self.registration.verify_original") == 2 and
          call_count(activate, "self.lane.step") == 2, "activation exchange")
    lease = activation["ManagerActivationReceiver.verify_plan_lease"]
    for op in ("open", "identity", "descriptor", "allowed_mask"):
        check(call_count(lease, "api." + op) == 2, "plan lease " + op)
    check(call_count(lease, "api.source_end_identity") == 1, "lease terminal identity")
    step = startup["StartupPeerLane.step"]
    check(call_count(step, "self.verify_link") == 2 and call_count(step, "self.check_time") == 3,
          "startup boundary checks")
    check(call_count(step, "self.read_exact") == 2 and call_count(step, "self.api.write") == 1,
          "startup frame accounting")
    check(call_count(startup["StartupPeerLane.__init__"], "api.budget.charge") == 1, "lane setup")
    check(call_count(startup["StartupPeerLane.verify_link"], "self.verify_original_peer") == 1,
          "lane peer")
    check(call_count(startup["StartupPeerLane.verify_link"], "self.api.budget.charge") == 1,
          "lane mode")
    check(call_count(startup["StartupPeerLane.read_exact"], "self.check_time") == 2 and
          call_count(startup["StartupPeerLane.read_exact"], "self.sdk.moment_ns") == 1, "idle polling")
    check("40000" in ast.unparse(sdk["moment_ns"]), "per-process R1 limit")
    check("8192" in ast.unparse(manager["persist_manager_file"]), "record chunks")
    check("transport_sdk" in ast.unparse(manager["load_manager_sdk"]), "shared SDK clock")
    check(call_count(manager["run_positive_manager"], "recheck_runtime_sources") == 2, "two full rechecks")
    check(call_count(manager["run_positive_manager"], "verify_original_authority") == 1, "initial peer")
    return {key: roles[key]["sha256"] for key in (
        "PositiveManager", "WindowsHostSDK", "AuthorityReferenceChannel", "AuthorityRegistration",
        "ManagerAuthorityEntry", "ObserverAuthorityEndpoint", "Observer", "PositiveDriver",
        "ManagerActivationReceiver", "StartupPeerLane"
    )}


def observed_capture(records):
    actual, account = records["measured"], records["account"]
    check(account["actual"] == doc(records["ledger"]["acceptance"])[
        "native_V1157_V1158_source_window_and_registration_clock"]["actual_fixture"], "fixture reference")
    check(actual["formal_role_starts"] == 0 and actual["all_capture_handles_closed"], "ordinary fixture")
    for row in actual["lanes"].values():
        read(row)
        check(row["EOF"] and row["thread_joined"] and row["issue"] is None, "raw streams")
    rows = {r[0]: r for r in actual["manager_charges"]["rows"] if r[1]}
    reads = rows["ReadFile_capture_overlapped"][2]
    results = rows["GetOverlappedResult_capture"][2]
    waits = rows["WaitForSingleObject_capture_event"][2]
    check(reads == results == sum(s["bytes"] for s in actual["lanes"].values()) + 2, "two EOFs")
    measured = reads + results + 2 * waits
    check(measured == account["observed"]["capture_read_result_and_wait_clock_reads"], "capture clock")
    check(actual["capture_end"]["clock_reads"] - actual["capture_start"]["clock_reads"] == measured + 2,
          "separate fixture writer closures")
    return {"reads": reads, "result_queries": results, "wait_iterations": waits,
            "clock_reads": measured, "requested_read_bytes": reads * 512 + results * 4,
            "selected_api_calls": reads + results + waits}


def selected_costs(records, measured):
    # Clock samples count charges, not the number of API calls within a charge.
    # A non-null package pointer contributes one extra charge per token check.
    work = records["work"]["conditional_modes"]["at_protected_plan_width_ceiling"]
    source = work["selected_manager_work_including_bootstrap_originals"]
    transport = work["separate_transport_SDK_and_single_plan_read"]
    catalog = records["draft"]["runtime_sources"]
    check(len(catalog) == 167 and sum(v["bytes"] + 1 for v in catalog) == 42824563, "current runtime")
    check(sum((v["bytes"] + 65535) // 65536 + 1 for v in catalog) == 935, "chunk count")
    check(records["draft"]["driver"]["bytes"] == 42737, "current Driver")
    tail = records["tail"]
    terminal = tail["source_terminal_recheck"]
    check(terminal["deduplicated_parents_plus_run_directory"]["instances"] == 28, "directory set")
    end_clocks = (terminal["runtime_file_final_identity"]["tail_calls"]
                  + terminal["two_bootstrap_originals"]["tail_calls"]
                  + terminal["deduplicated_parents_plus_run_directory"]["tail_calls"]
                  + 2 * terminal["descriptor_and_ordinary_access"]["instances"])
    check(end_clocks == 466 and tail["source_and_parent_closure"]["tail_calls"] == 196, "terminal clocks")
    checks = records["account"]["conditional_control_client_clock"]["fixed_charges"]
    check(sum(checks.values()) == 45, "selected registration base")
    stages = {
        "capture_reads_results_and_waits": measured["clock_reads"],
        "transport_budget_initial_clock": 1,
        "activation_deadline_host_and_two_original_checks": 1 + 13 + 2 * 4,
        "plan_and_parent_lease_and_file_end_identity": 2 * (1 + 4 + 1 + 1) + 2,
        "startup_lane_setup": 1,
        "four_startup_link_rechecks": 4 * (2 + 3 + 1),
        "startup_step_time_checks_and_ack_write": 2 + 3 + 1,
        "startup_minimum_two_positive_polls": 2 * 3,
        "runtime_bootstrap_and_first_recheck": source["sdk_charge_clock_invocations"],
        "final_source_identity_and_descriptor_checks": end_clocks,
        "ordinary_source_and_bootstrap_closes": tail["source_and_parent_closure"]["tail_calls"],
        "manager_transport_entry_deadline_admin_and_authority": 1 + 13 + 4,
        "control_endpoint_connection": 2 + 2 + 5,
        "SDK_and_plan_initial_transport_reads": transport["sdk_charge_clock_invocations"],
        "bound_transport_deadline": 1,
        "channel_setup_and_two_registration_exchanges_before_polls": sum(checks.values()),
        "manager_budget_and_clock_sample": 1 + 2,
        "manager_self_and_console": 13 + 13,
        "ordinary_access_context_and_final_close": 5 + 1,
        "console_handle_final_close": 1,
        "authority_verification_initial_and_after_each_registration": 3 * (2 + 3 + 8),
        "two_registration_wrappers_deadline_reads": 4,
        "authority_query_copy": 1,
        "create_control_directory_open_identity_and_permissions": 2 + 1 + 4 + 2,
        "precreation_files_three_identified_one_recipe": 3 * 9 + 5,
        "read_back_contract_with_EOF": 12,
        "ack_pair_and_bootstrap_stdin": 2 + 3,
        "capture_kernel_and_two_pipe_pairs_with_descriptor_checks": 1 + 2 * (7 + 4),
        "two_inheritance_set_check_clear_sequences": 6,
        "ordinary_environment_and_creation_charge_groups": 5 + 6,
        "observer_birth_token_and_descriptor": 3 + 8 + 1,
        "launch_copy_releases_and_resume_and_thread_close": 5 + 2,
        "offer_wait_clock_and_two_query_fingerprints": 1 + 2 * (1 + 3),
        "observer_ACK_write": 1,
        "three_remaining_time_checks": 3,
        "process_wait_peak_exit_and_original_closes": sum(
            item["tail_calls"] for item in tail["other_known_process_operations"].values()),
        "observer_result_read_with_EOF": tail["observer_receipt_file_request"]["tail_calls"],
        "two_nonempty_raw_archives_up_to_8192_each": 2 * 9,
        "capture_reader_and_event_closures": 4,
        "management_result_fixed_charges_excluding_chunks": 8,
        "final_control_guard_close_attempt": 1,
    }
    # Eight token checks: activation self, transport self, manager self,
    # console, three authority verifications, and the observed child.
    check(stages["process_wait_peak_exit_and_original_closes"] == 15, "tail schedule")
    return stages


def scenario(fixed, chunks, package_charges, recovery):
    total = fixed + chunks + package_charges + recovery
    limit = 40000
    boundary = (limit - total) // 6
    tests = {}
    for count in sorted({2, 256, boundary, boundary + 1, 323, 512}):
        demand = total + 6 * count
        tests[str(count)] = {"selected_clock_demand": demand, "margin": limit - demand}
    check(tests[str(boundary)]["margin"] >= 0 > tests[str(boundary + 1)]["margin"], "integer boundary")
    return {"result_write_chunks": chunks, "possible_package_charges": package_charges,
            "additional_unknown_file_charges": recovery,
            "fixed_clock_sum_before_polls": total, "equal_poll_boundary": boundary,
            "remaining_for_additional_clocks_after_256_each": tests["256"]["margin"], "cases": tests}


def reconstruct():
    refs, records = inputs()
    hashes = published_terms(records)
    capture = observed_capture(records)
    stages = selected_costs(records, capture)
    total = sum(stages.values())
    rows = records["frames"]["measured_frame_table"][:2]
    check([r["request_frame_bytes"] for r in rows] == [661, 702], "registration frame widths")
    check([r["response_frame_bytes"] for r in rows] == [832, 701], "registration response widths")
    # The client count includes the resolver, three local originals, four
    # peer verifications and two writes. A poll may require a body read.
    io = {"registration_client_calls_before_polls_and_body_reads": 2 + 3 * 4 + 4 * 6 + 2,
          "fixed_original_and_endpoint_requested_bytes": 3 * 1064 + 4 * 1072,
          "modeled_response_frame_bytes": sum(row["response_frame_bytes"] for row in rows),
          "modeled_request_frame_bytes": sum(row["request_frame_bytes"] for row in rows)}
    io["at_256_polls_each_request_bytes_with_exact_frame_reads"] = (
        io["fixed_original_and_endpoint_requested_bytes"] + 4 * 512 + io["modeled_response_frame_bytes"])
    io["at_256_polls_each_max_selected_calls"] = io["registration_client_calls_before_polls_and_body_reads"] + 2 * 512
    return {
        "schema": "g2-v1160-selected-manager-and-channel-clock/1",
        "state": "CONDITIONAL_MANAGER_CLOCK_WITH_TRANSPORT_REGISTRATION_AND_TERMINAL_CHARGES",
        "references": refs, "code_sha256": hashes, "measured_capture_only": capture,
        "source_derived_and_measured_clock_rows": stages, "selected_roles_client_R2": io,
        "cases": {"small_result": scenario(total, 1, 0, 0),
                  "full_result_no_package": scenario(total, 64, 0, 0),
                  "full_result_cap": scenario(total, 64, 8, 0),
                  "guard_close_failure_no_package": scenario(total, 64, 0, 72),
                  "guard_close_failure_and_full_unknown_cap": scenario(total, 64, 8, 72)},
        "method": "Use the V1157 ReadFile/result/wait charges only. Count one transport budget and one shared SDK clock. Activation includes a minimum of two positive read polls. Each additional positive startup poll adds three clocks and each empty startup poll adds four. Each registration poll adds three. Each extra overlapped wait adds two.",
        "scope": "Arithmetic across pinned source and earlier component receipts. The V767 frame widths are model values. The captured byte and wait schedule is conditional. The two large-file cases are cap reservations. No actual formal timing, emission or overrun is inferred.",
        "missing": ["Outer source loading, startup endpoint creation, waits beyond the modeled counts and final release of outer-owned handles",
                    "Runtime errors, other failure positions, unconfirmed operations and late custody",
                    "Actual same-window registration timing and endpoint and issuer qualification"],
        "formal_approved_resources": records["draft"]["formal_approved_resources"],
        "formal_dispatch_allowed": False, "formal_actual_overrun": "UNKNOWN",
        "formal_native_starts": 0, "formal_native_remaining": 1, "role_starts": 0, "protected_writes": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true")
    args = parser.parse_args()
    record = reconstruct()
    raw = (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if args.archive:
        with OUTPUT.open("xb") as stream:
            check(stream.write(raw) == len(raw), "short archive")
    check(OUTPUT.read_bytes() == raw, "archive differs from recalculation")
    print(json.dumps({"sha256": sha256(raw).hexdigest(), "cases": record["cases"],
                      "registration": record["selected_roles_client_R2"]}))


if __name__ == "__main__":
    main()
