from base64 import b64decode, b64encode
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.request import Request, build_opener, ProxyHandler
from uuid import uuid4

root = Path("evidence")
trust = root / "trust/native-manifest-verification/peer-verification-52d554544497"
count = root / "dual-app/native-count-control"
account = json.loads(Path("private/gitea-bootstrap.json").read_bytes())
basic = b64encode((account["user"] + ":" + account["lab_only_password"]).encode()).decode()
client = build_opener(ProxyHandler({}))


def save(path, item):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(item, out, indent=2)
        out.write("\n")


def datum(path):
    return json.loads(path.read_bytes())


def git_read(repo, *args):
    argv = ["docker", "compose", "exec", "-T", "-u", "git", "gitea", "git",
            f"--git-dir=/data/git/repositories/{account['user']}/{repo}.git", *args]
    run = subprocess.run(argv, capture_output=True, timeout=20)
    if run.returncode:
        raise RuntimeError(f"Read-only git command exit {run.returncode}")
    return argv, run.stdout


def commit_get(path, file, lineage):
    call = str(uuid4())
    start = datetime.now(timezone.utc).isoformat()
    req = Request("http://127.0.0.1:18760/read/gitea" + path,
                  headers={"Authorization": "Basic " + basic, "X-Lab-Lineage": lineage,
                           "X-Lab-Call": call})
    with client.open(req, timeout=12) as response:
        raw = response.read().decode("utf-8")
        assert account["lab_only_password"] not in raw and basic not in raw
        save(file, {"call_id": call, "lineage": lineage, "path": path,
                    "http_status": response.code, "server_date": response.headers["Date"],
                    "started_utc": start, "ended_utc": datetime.now(timezone.utc).isoformat(),
                    "response_body": raw})
    return json.loads(raw)


if sys.argv[1:] == []:
    fixture = trust.name
    commits = {}
    for case, filename, expected in [("enrolled", "11-gitea-enrolled.json", True),
                                      ("unregistered", "12-gitea-unregistered.json", False)]:
        prior = datum(trust / filename)
        new = commit_get(prior["path"], trust / ("15-gitea-after-restart-" + case + ".json"), fixture)
        verification = new.get("verification") or new["commit"]["verification"]
        old = json.loads(prior["response_body"])
        assert old["sha"] == new["sha"]
        assert verification["verified"] is expected, verification["reason"]
        commits[case] = {
            "commit": new["sha"], "verified": verification["verified"], "reason": verification["reason"],
            "preconfiguration_verified": (old.get("verification") or old["commit"]["verification"])["verified"],
        }

    good, bad = [commits[case]["commit"] for case in ("enrolled", "unregistered")]
    assert all(re.fullmatch(r"[0-9a-f]{40}", ref) for ref in (good, bad))
    epoch = (root / "trust/manifest-epoch2.json").read_bytes()
    argv, blob = git_read(fixture, "cat-file", "blob", good + ":manifest-epoch2.json")
    tree_command, trees_raw = git_read(fixture, "rev-parse", good + "^{tree}", bad + "^{tree}")
    trees = trees_raw.decode().splitlines()
    assert blob == epoch and len(trees) == 2 and trees[0] == trees[1]
    with (trust / "16-manifest-epoch2-from-gitea.blob").open("xb") as out:
        out.write(blob)
    save(trust / "16-gitea-blob-readback.json", {
        "argv": argv, "exit_code": 0, "sha256": sha256(blob).hexdigest(),
        "tree_command": tree_command, "tree_exit_code": 0, "trees": trees,
        "scope": "Repository object read from the persisted Gitea volume; native verification is supplied by separate Gitea API responses.",
    })
    before = datum(trust / "14-gitea-apply-native-trust.json")
    positive = json.loads(datum(trust / "05-bao-verify-exact.json")["response_body"])
    altered = json.loads(datum(trust / "06-bao-verify-altered.json")["response_body"])
    assert positive["data"]["valid"] is True and altered["data"]["valid"] is False
    assert b64decode(datum(trust / "05-bao-verify-exact.json")["request_body"]["input"]) == epoch
    enrollment = datum(trust / "enrollment.json")
    assert enrollment["epoch_manifest_sha256"] == sha256(epoch).hexdigest()
    save(trust / "RESULT.json", {
        "scope": "LAB_ONLY_TRUST_ANCHOR",
        "enrollment": "Two public fixture signers, root-signed locally, independently verified via fresh offline OpenSSL contexts; application enrollment from verified fixtures.",
        "manifest_epoch": 2, "manifest_sha256": sha256(epoch).hexdigest(),
        "openbao_native_valid": True, "openbao_native_altered_valid": False,
        "openbao_native_positive_request_id": positive["request_id"],
        "openbao_native_altered_request_id": altered["request_id"],
        "gitea_before_trust_config_neither_commit_verified": not any(r["preconfiguration_verified"] for r in commits.values()),
        "gitea_after_restart": commits, "gitea_container_recreated": before["before_id"] != before["after_id"],
        "gitea_persistent_volume_reused": before["before_volume"] == before["after_volume"],
        "identical_git_trees": trees[0], "exact_gitea_persisted_manifest_bytes": True,
        "native_business_enforcement": False, "native_application_CMS_validation": False,
        "native_anti_rollback_guarantee": False, "fixture_private_signers_held_by_host": True,
    })

    prior = datum(count / "RESULT.json")
    lineage, request_id, git_commit = (prior[k] for k in
        ("lineage", "a_native_request_id", "b_user_visible_commit"))
    audit_path = "/openbao/data/m606-audit.jsonl"
    audit_command = ["docker", "compose", "exec", "-T", "bao", "cat", audit_path]
    audit = subprocess.run(audit_command, capture_output=True, timeout=20, check=True)
    selected = [line for line in audit.stdout.splitlines()
                if lineage.encode() in line and request_id.encode() in line]
    data = [json.loads(line) for line in selected]
    assert {row["type"] for row in data} == {"request", "response"}
    assert all(row["request"]["id"] == request_id and row["request"]["path"] == "rotation/data/" + lineage for row in data)
    auth = json.loads(Path("private/openbao-bootstrap.json").read_bytes())
    assert not any(auth[k].encode() in line for k in auth for line in selected)
    with (count / "07-openbao-matched-request-response.jsonl").open("xb") as file:
        for line in selected:
            file.write(line + b"\n")

    git_command, ref_bytes = git_read(account["repo"], "cat-file", "blob", git_commit + ":reference.json")
    ref = json.loads(ref_bytes)
    assert ref["lineage"] == lineage and ref["native_request_id"] == request_id and ref["version"] == 2
    b_write = datum(count / "06-b-ref-commit.json")
    assert ref_bytes == b64decode(b_write["request"]["body"]["content"])
    with (count / "08-gitea-persisted-reference.blob").open("xb") as out:
        out.write(ref_bytes)

elif sys.argv[1:] != ["--finish-count-readback"]:
    raise SystemExit("Unknown arguments")

prior = datum(count / "RESULT.json")
lineage, request_id, git_commit = (prior[k] for k in
    ("lineage", "a_native_request_id", "b_user_visible_commit"))
data = [json.loads(line) for line in (count / "07-openbao-matched-request-response.jsonl").read_bytes().splitlines()]
ref_bytes = (count / "08-gitea-persisted-reference.blob").read_bytes()
b_write = datum(count / "06-b-ref-commit.json")
assert all(row["request"]["id"] == request_id for row in data) and len(data) == 2
assert ref_bytes == b64decode(b_write["request"]["body"]["content"])
audit_command = ["docker", "compose", "exec", "-T", "bao", "cat", "/openbao/data/m606-audit.jsonl"]
git_command = ["docker", "compose", "exec", "-T", "-u", "git", "gitea", "git",
               f"--git-dir=/data/git/repositories/{account['user']}/{account['repo']}.git",
               "cat-file", "blob", git_commit + ":reference.json"]
log_cmd = ["docker", "compose", "logs", "--no-log-prefix", "gateway"]
gateway = subprocess.run(log_cmd, capture_output=True, timeout=20, check=True)
lineage_lines = [line for line in gateway.stdout.splitlines() if lineage.encode() in line]
gw_lines = [line for line in lineage_lines if line.startswith(b"{")]
gw = [json.loads(line) for line in gw_lines]
assert any(g["call"] == b_write["call_id"] and g["upstream_status"] == "200" for g in gw)
with (count / "09-gateway-count-lineage.jsonl").open("xb") as out:
    for line in gw_lines:
        out.write(line + b"\n")
save(count / "AUDIT_BINDING.json", {
    "scope": "read-only later observation of original measurement; configuration and verification calls excluded from measurement",
    "lineage": lineage, "openbao_read_command": audit_command, "audit_readback_available": True,
    "audit_records_bound_to_measurement": len(data), "native_openbao_request_id": request_id,
    "gitea_read_command": git_command, "read_gitea_exit": 0, "gitea_original_commit": git_commit,
    "git_blob_sha256": sha256(ref_bytes).hexdigest(),
    "matched_gateway_records": len(gw), "gateway_log_command": log_cmd,
    "matching_gateway_diagnostic_non_access_lines": len(lineage_lines) - len(gw_lines),
    "first_export_failed_parsing_mixed_access_and_diagnostic_stream": True,
    "non_access_diagnostics_omitted_to_avoid_exporting_ticket_query_strings": True,
    "openbao_raft_committed_and_applied_indexes": [prior["a_raft_indexes_before"], prior["a_raft_indexes_after"]],
    "gitea_git_ref_advances": prior["b_branch_commit_count"],
    "legacy_full_metric": "UNKNOWN", "new_total_internal_commit_count": "UNKNOWN",
})
print("Native positive/negative verification and historic count-lineage binding recorded.")
