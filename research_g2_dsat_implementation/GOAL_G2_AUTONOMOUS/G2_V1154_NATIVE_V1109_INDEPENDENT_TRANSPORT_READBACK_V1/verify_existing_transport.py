"""Verify an existing V1109 synthetic diagnostic. No role or pipe is opened."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = ROOT / "G2_V1109_NATIVE_ACTUAL_INDEPENDENT_START_TRANSPORT_V1"
ROLES = ("consumer", "provider")
CASES = ("normal", "stale", "late")
PINS = {
    "package.frozen.json": "fdac082fbb1b15c2f2b0ac6664fec4d458d4679b59917222978a5b11d9913889",
    "transport.intent.json": "f99a353cde347e6a42b85739e2887ecd828625ca2bf27d08c77fb69fdfdc52e3",
    "transport.actual.json": "982f6477f472e222c87ab19b4613a6817c80074cb834baddfca6d472c4d7e7ea",
}


def check(predicate, issue):
    if not predicate:
        raise ValueError(issue)


def unique(pairs):
    obj = dict(pairs)
    check(len(pairs) == len(obj), "duplicate JSON field")
    return obj


def parse(data):
    return json.loads(data, object_pairs_hook=unique)


def fingerprint(path, data):
    return {"path": str(path), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def canonical(obj):
    return json.dumps(obj, ensure_ascii=True, separators=(",", ":"), sort_keys=True,
                      allow_nan=False).encode("ascii") + b"\n"


def verify_wire(value, sender, recipient, reply=False):
    envelope = {"action": "independent_start_receipt", "sequence": 1, "value": value}
    if reply:
        envelope["status"] = "CONFIRMED"
    body = canonical(envelope)
    packet = len(body).to_bytes(4, "little") + body
    expected = {"requested": len(packet), "sha256": sha256(packet).hexdigest()}
    check(sender["writes"] == [expected], "reconstructed frame digest")
    check(sender["meter"]["write_requests"] == len(packet), "write meter")
    check(recipient["reads"] == [{"requested": n, "returned": n} for n in (4, len(body))],
          "read boundaries")
    return expected


def verify_case(case, consumer, provider, client_id, peer_id):
    request_time = consumer["times"]
    decision_time = provider["times"]
    deadline = int(request_time["deadline_ns"])
    check(request_time["deadline_ns"] == decision_time["request_deadline_ns"], "deadline mismatch")
    opened = int(request_time["entered_ns"])
    decided = int(decision_time["decide_returned_ns"])
    received = int(request_time["returned_ns"])
    check(opened <= int(decision_time["decide_entered_ns"]) < deadline, "decision entry")
    check(int(decision_time["decide_entered_ns"]) <= decided, "decision order")
    check(deadline - opened == (1_500_000_000 if case == "late" else 4_000_000_000), "window")
    challenge = {"normal": "1", "stale": "2", "late": "3"}[case]
    review = {"commit_sha256": "c" * 64, "post_commit_challenge": challenge * 64, "entry_resumes": 0}
    for offset, role in enumerate(("issuer", "entry", "observer")):
        review[role + "_pid"] = 2**32 - 1 - offset
        review[role + "_created"] = str(2**64 - 1)
    request = {"review": review, "deadline_ns": str(deadline),
               "authority_pid": client_id, "decision_owner_pid": peer_id}
    request_hash = sha256(canonical(request)).hexdigest()
    check(decision_time["request_sha256"] == request_hash, "provider request digest")
    sent = verify_wire(request, consumer, provider)
    reply = None
    if case == "late":
        check(consumer["state"] == provider["state"] == "AUTHORITY_REFERENCE_DEADLINE", "deadline status")
        check(decided >= deadline + 20_000_000 and received >= deadline, "late timing")
        check(not provider["writes"] and not consumer["reads"] and provider["meter"]["write_requests"] == 0,
              "late response must be absent")
    else:
        expected_status = "ONE_SYNTHETIC_START_REFERENCE_BOUND" if case == "normal" else "START_RECEIPT_REQUEST_MISMATCH"
        check(consumer["state"] == expected_status and provider["state"] == "INDEPENDENT_DECISION_REPLY_SENT", case)
        check(decided <= received < deadline, "response cutoff")
        fixture_ref = {"path": str(SITE / "REFERENCE_ONLY_DO_NOT_CREATE" / "independent_start_approval.json"),
                       "identity": "a" * 48, "bytes": 8192, "sha256": "a" * 64}
        response = {"decision": "APPROVE", "approval": fixture_ref,
                    "request_sha256": request_hash if case == "normal" else "0" * 64}
        reply = verify_wire(response, provider, consumer, reply=True)
    return {"consumer": consumer["state"], "provider": provider["state"],
            "request_payload_sha256": request_hash, "reconstructed_request": sent,
            "reconstructed_response": reply, "consumer_elapsed_ns": received - opened,
            "consumer_return_minus_deadline_ns": received - deadline,
            "decision_return_minus_deadline_ns": decided - deadline,
            "measured_exchange_deltas": {name: consumer["meter"][name] + provider["meter"][name]
                                         for name in ("calls", "read_requests", "write_requests", "clock_reads")}}


def verify():
    roots, documents, lanes = {}, {}, {}
    for name, expected in PINS.items():
        path = SITE / name
        data = path.read_bytes()
        roots[name] = fingerprint(path, data)
        check(roots[name]["sha256"] == expected, name)
        documents[name] = parse(data)
    package, intent, actual = (documents[name] for name in PINS)
    for name, row in package["artifacts"].items():
        path = SITE / name
        check(fingerprint(path, path.read_bytes()) == row, name)
    for field, name in (("wrapper_sha", "start_transport_from_existing_console.ps1"),
                        ("role_source", "start_transport_roles.py"), ("input_sha256", "inputs.json")):
        check(intent[field] == package["artifacts"][name]["sha256"], field)
    check(intent["state"] == "V1109_SINGLE_DIAGNOSTIC_INTENT" and intent["formal_native_starts"] == 0, "intent")
    host = package["host"]
    check(intent["console"] == actual["console"] == {"pid": host["pid"], "created": host["created"], "exited": "0"}, "host")
    check(actual["state"] == package["expected_success_marker"] and actual["issue"] is None, "result")
    check(set(actual["direct_processes"]) == set(actual["exchanges"]) == set(ROLES), "role set")
    check(actual["starts_intended"] == actual["starts_observed"] == actual["query_wait_copies"]
          == intent["max_direct_starts"] == package["two_original_peer_processes_max"] == 2, "start accounting")
    zeros = ("automatic_retries", "documents_issued", "document_body_reads", "formal_native_starts",
             "protected_writes", "credential_reads")
    check(all(actual[key] == 0 for key in zeros) and actual["formal_native_remaining"] == 1, "scope")
    check(not (SITE / "REFERENCE_ONLY_DO_NOT_CREATE").exists(), "synthetic reference directory")
    originals = {}
    meters = {}
    limits = package["per_peer_sdk_selected_caps"]
    for role in ROLES:
        row = actual["direct_processes"][role]
        start, end = row["birth"], row["terminal"]
        check(start["pid"] == end["pid"] and start["created"] == end["created"], "original process")
        check(int(start["exited"]) == 0 and int(host["created"]) < int(start["created"]) < int(end["exited"]), "times")
        check(row["exit_code"] == 0 and row["original_close_returned"] is True, "terminal close")
        streams = {}
        for lane in ("stdout", "stderr"):
            body = base64.b64decode(row[lane + "_base64"], validate=True)
            check(row[lane + "_eof"] is True and len(body) <= package["per_raw_lane"]["retained_bytes"], lane)
            filename = f"{role}.{lane}.raw"
            lanes[filename] = body
            streams[lane] = {**fingerprint(HERE / filename, body), "EOF": True}
        check(not lanes[role + ".stderr.raw"], "stderr")
        lines = lanes[role + ".stdout.raw"].splitlines(keepends=True)
        check(all(line.endswith(b"\n") for line in lines), "original line termination")
        frames = [parse(line) for line in lines]
        phases = ["DIRECT_ORIGINAL_BOUND", "DIAGNOSTIC_EXCHANGE_COMPLETE", "ROLE_CLOSED"]
        if role == "provider":
            phases.insert(1, "PROVIDER_LISTENING")
            descriptors = frames[1]["descriptors"]
            check(set(descriptors) == set(CASES) and all(d["ordinary_maximum"] == 0 for d in descriptors.values()), "listener protection")
        check([frame["phase"] for frame in frames] == phases, "frame order")
        birth = frames[0]["birth"]
        check(start["pid"] == birth["pid"] and int(start["created"]) == birth["created"], "role birth")
        check(birth["exited"] == 0 and not birth["in_job"] and frames[0]["parent"] == host["pid"], "parent")
        check(frames[0]["role"] == frames[-1]["role"] == role and frames[-1]["formal_native_starts"] == 0, "role")
        exchange = frames[-2]
        check(exchange == actual["exchanges"][role] and exchange["role"] == role and set(exchange["effects"]) == set(CASES), "raw exchange")
        meter = frames[-1]["meter"]
        check(meter["live_handles"] == meter["process_starts"] == meter["created_files"] == meter["created_directories"] == 0, "role closure")
        # The emitter samples its meter before the last write and flush.
        check(meter["write_requests"] == sum(map(len, lines[:-1])) + sum(item["meter"]["write_requests"] for item in exchange["effects"].values()), "output costs")
        corrected = dict(meter)
        corrected["calls"] += 2
        corrected["write_requests"] += len(lines[-1])
        corrected["clock_reads"] += 1
        check(corrected["calls"] <= limits["work_calls"] and corrected["read_requests"] <= limits["work_read_bytes"]
              and corrected["peak_handles"] <= limits["handles"] and corrected["tail_calls"] <= limits["tail_calls"]
              and corrected["tail_read_requests"] <= limits["tail_read_bytes"], "peer budget")
        meters[role] = corrected
        originals[role] = {"birth": birth, "terminal": end, "exit_code": row["exit_code"],
                           "original_close_returned": True, "streams": streams,
                           "outer_stream_requests_combined": row["stream_request_bytes"],
                           "before_last_frame": meter, "last_frame_bytes": len(lines[-1])}
    check(len({originals[r]["birth"]["pid"] for r in ROLES} | {host["pid"]}) == 3, "distinct processes")
    for role, other in (("consumer", "provider"), ("provider", "consumer")):
        check(actual["exchanges"][role]["peer"] == originals[other]["birth"], "reciprocal peer")
    outcomes = {}
    for label in CASES:
        outcomes[label] = verify_case(label, actual["exchanges"]["consumer"]["effects"][label],
                                      actual["exchanges"]["provider"]["effects"][label],
                                      originals["consumer"]["birth"]["pid"], originals["provider"]["birth"]["pid"])
    return lanes, {
        "schema": "g2-v1154-independent-synthetic-start-readback/1",
        "state": "PASS_V1109_ORIGINAL_STREAMS_AND_RECONSTRUCTED_DIAGNOSTIC_FRAMES",
        "evidence": roots, "host": host, "direct_processes": originals, "cases": outcomes,
        "per_peer_selected_meters_with_derived_final_emit": meters,
        "peers_selected_totals": {key: sum(m[key] for m in meters.values()) for key in ("calls", "read_requests", "write_requests", "clock_reads")},
        "outer_raw_stream_requests": sum(o["outer_stream_requests_combined"] for o in originals.values()),
        "outer_stream_bytes_retained": sum(map(len, lanes.values())),
        "scope": "Actual two-process diagnostic with synthetic references only. Wire digests reconstructed from the frozen fixture and observed times and identities. The SDK totals include the final emit charge by source derivation. Outer requests are a separate aggregate. No signed START, formal approval, or live production issuer is established.",
        "diagnostic_attempts_remaining": 0, "diagnostic_process_starts": 2,
        "formal_native_starts": 0, "formal_native_remaining": 1, "formal_dispatch_allowed": False,
        "documents_issued": 0, "credential_reads": 0, "automatic_retries": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true")
    args = parser.parse_args()
    lanes, result = verify()
    name = "independent_readback.actual.json"
    files = {**lanes, name: (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")}
    for leaf, body in files.items():
        path = HERE / leaf
        if args.archive and not path.exists():
            with path.open("xb") as stream:
                check(stream.write(body) == len(body), leaf)
        check(path.read_bytes() == body, leaf)
    print(json.dumps({"receipt": fingerprint(HERE / name, files[name]), "state": result["state"],
                      "meters": result["peers_selected_totals"], "outer": result["outer_raw_stream_requests"],
                      "retained": result["outer_stream_bytes_retained"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
