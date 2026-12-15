"""Bind one captured Gitea SQL trace and queue snapshot to the recorded Git commit."""
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from reverse_order_probe import sanitize

KEY = "m606-txcounter-7c6a5d83bc3746e9"
PUBLIC = Path("evidence/dual-app/native-sql-trace") / KEY
PRIVATE = Path("private/native-sql-trace") / KEY
parse_time = datetime.fromisoformat


def load(name):
    return json.loads((PUBLIC / (name + ".json")).read_bytes())


def save(name, obj):
    with (PUBLIC / (name + ".json")).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(obj, stream, indent=2)
        stream.write("\n")


def collect(capture, result, repo_id):
    head = result["git_ref_after"]
    stop = max(PUBLIC.glob("13-post-write-sqlite-?-raw.json"))
    begin = parse_time(load("08-sqlite-immediately-before-b-raw")["ended_utc"])
    end = parse_time(json.loads(stop.read_bytes())["ended_utc"])
    native = (PRIVATE / "stdout").read_bytes()
    assert sha256(native).hexdigest() == capture["stdout_sha256"]
    assert (PRIVATE / "stderr").read_bytes() == b""
    selected, license_deletes = [], []
    for raw in native.splitlines():
        text = raw.decode()
        if "[SQL]" not in text:
            continue
        clock = text.split(" ", 1)[0]
        shape, sep, args = text.split("[SQL]", 1)[1].strip().partition(" [")
        assert sep
        if shape.startswith(("INSERT", "DELETE", "UPDATE")) and "repo_license" in shape:
            if args.startswith(f"{repo_id}] -"):
                license_deletes.append((shape.split()[0], clock))
        if not begin <= parse_time(clock) <= end:
            continue
        if not re.match(r"^(BEGIN|COMMIT|ROLLBACK|UPDATE|INSERT|DELETE|REPLACE)\b", shape):
            continue
        if shape.startswith("UPDATE") and "repo_indexer_status" in shape:
            assert args.startswith(f"{head} ")
            classification = "indexer_checkpoint"
        elif shape.startswith("UPDATE") and "branch" in shape:
            assert head in args and KEY in args and f" {repo_id} main] -" in args
            classification = "branch_mirror"
        elif shape.startswith("INSERT") and chr(96) + "action" + chr(96) in shape:
            token = args.split()
            assert head in args and token[1] == "commit_repo" and int(token[3]) == repo_id
            classification = "feed_activity"
        elif shape.startswith("UPDATE") and "git_size" in shape:
            assert f" {repo_id}] -" in args
            classification = "repo_size"
        elif shape.startswith("UPDATE repository SET updated_unix"):
            assert f" {repo_id}] -" in args
            classification = "repo_time"
        elif shape.startswith("DELETE") and "repo_license" in shape:
            assert args.startswith(f"{repo_id}] -")
            classification = "clean_empty_license_records"
        else:
            assert shape in ("BEGIN TRANSACTION", "COMMIT")
            classification = shape.lower().replace(" ", "_")
        selected.append({"utc": clock, "statement": shape, "classification": classification,
                         "raw_native_line_sha256": sha256(raw).hexdigest(),
                         "target_repository_id": repo_id if classification not in ("begin_transaction", "commit") else None})
    group = [r["classification"] for r in selected]
    assert group == ["begin_transaction", "branch_mirror", "commit", "repo_size", "clean_empty_license_records",
                     "begin_transaction", "feed_activity", "commit", "repo_time",
                     "begin_transaction", "indexer_checkpoint", "commit"], group
    assert len(license_deletes) == 2 and all(kind == "DELETE" for kind, _ in license_deletes)
    save("SQL_EVENT_READBACK", {
        "bounded_by_native_file_counter_samples": [begin.isoformat(), end.isoformat()],
        "native_log_sha256": capture["stdout_sha256"], "event_rows": selected,
        "target_repo_license_deletes_in_captured_fixture_lifetime": license_deletes,
        "export_policy": "Nonessential argument values omitted; original line hashes available.",
    })
    return native.count(b"[SQL]")


def read_projection(repo_id, head, baseline):
    cli = ["docker", "compose", "exec", "-T", "-u", "git", "gitea",
           "sqlite3", "-readonly", "-json", "/data/gitea/gitea.db"]
    query = f"""SELECT json_object(
        'repo', (SELECT json_object('id',id,'git_size',git_size,'updated_unix',updated_unix) FROM repository WHERE id={repo_id}),
        'indexed',(SELECT json_object('id',id,'repo_id',repo_id,'commit_sha',commit_sha,'type',indexer_type) FROM repo_indexer_status WHERE repo_id={repo_id}),
        'license_rows',(SELECT count(*) FROM repo_license WHERE repo_id={repo_id})
    ) as readonly_check"""
    result = subprocess.run(cli + [query], capture_output=True, timeout=12, check=True)
    raw = result.stdout.decode()
    assert raw == sanitize(raw)
    record = json.loads(json.loads(raw)[0]["readonly_check"])
    assert record["indexed"]["commit_sha"] == head and record["indexed"]["repo_id"] == repo_id
    assert record["repo"]["updated_unix"] > baseline["projection"]["repo"]["updated_unix"]
    assert record["repo"]["git_size"] > baseline["projection"]["repo"]["git_size"]
    assert record["license_rows"] == 0
    save("SQLITE_PERSISTED_INDEXER_READBACK", {
        "argv": cli + [query], "exit_code": result.returncode, "stdout": raw, "projection": record,
    })


def verify_toggle(capture, line_count):
    after = load("trace-check-logging-off")
    end = (parse_time(after["ended_utc"]) + timedelta(seconds=2)).isoformat()
    cmd = ["docker", "logs", "--timestamps", "--since", after["started_utc"],
           "--until", end, capture["container_id"]]
    probe = subprocess.run(cmd, capture_output=True, timeout=12, check=True)
    output = probe.stdout + probe.stderr
    matches = [sanitize(row.decode()) for row in output.splitlines() if KEY.encode() in row]
    assert b"[SQL]" not in output and any("HTTPRequest" in line for line in matches)
    save("TRACE_TOGGLE_RESULT", {
        "capture_window_sql_lines": line_count, "post_disable_read_http_status": after["http_status"],
        "post_disable_sql_lines": 0, "same_app_container": capture["container_id"],
        "readback_log_records": matches, "argv": cmd, "router_log_arrived_after_http_response": True,
    })


if __name__ == "__main__":
    capture = load("TRACE_CAPTURE")
    result = load("RESULT")
    before = load("08-sqlite-immediately-before-b")
    repo = before["projection"]["repo"]["id"]
    native_lines = collect(capture, result, repo)
    read_projection(repo, result["git_ref_after"], before)
    verify_toggle(capture, native_lines)
    wal = load("QUEUE_WAL_REPLAY")
    assert wal["snapshot_sha256"] == load("QUEUE_SNAPSHOT")["sha256"]
    put, remove = wal["matched_operations"]
    assert put["Kind"] == "put" and remove["Kind"] == "delete"
    assert put["KeyHex"] == remove["KeyHex"] and put["BatchSequence"] < remove["BatchSequence"]
    assert wal["target_git_sha"] == result["git_ref_after"] and wal["records_checked_with_crc"] == 141
    assert result["sqlite_file_change_counter_delta"] == 5
    assert result["control_sqlite_counter_change_without_B_business_write"] == 0
    save("ATTRIBUTION_RESULT", {
        "scope": "This lineage in an ordinary single-host service-persistence observation window.",
        "lineage": KEY, "git_commit": result["git_ref_after"],
        "native_statement_writes_corresponding_to_observed_sqlite_counter_advances": 5,
        "explicit_sqlite_commit_groups": ["branch_mirror", "feed_activity", "indexer_checkpoint"],
        "standalone_auto_commit_updates": ["repo_size", "repo_time"],
        "matching_sqlite_counter_delta": 5,
        "license_cleanup_statement_observed_with_target_repo_empty": True,
        "raft_committed_index_advances": 1, "git_branch_commit_advances": 1,
        "native_raft_git_sqlite_subtotal": 7,
        "gitea_push_update_wal_batches_confirmed": {"enqueue": put["BatchSequence"], "remove": remove["BatchSequence"]},
        "all_persistent_queue_or_auxiliary_domain_writes_attributed": False,
        "full_cross_domain_durable_commit_count": "UNKNOWN", "candidate_separation_witnesses": 0,
    })
    print("Five attributed SQLite writes, seven native subtotal, two associated push-queue records.")

