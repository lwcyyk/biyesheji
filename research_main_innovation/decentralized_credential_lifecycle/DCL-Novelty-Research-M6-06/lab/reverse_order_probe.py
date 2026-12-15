"""Exercise B-first controls using live stock APIs and entirely synthetic fixtures."""
from base64 import b64decode, b64encode, urlsafe_b64encode
from datetime import datetime, timezone
from hashlib import md5
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, ProxyHandler, build_opener
from uuid import uuid4

ROOT = Path("evidence/dual-app")
SOURCE = Path("private")
BAO = json.loads((SOURCE / "openbao-bootstrap.json").read_bytes())
GITEA = json.loads((SOURCE / "gitea-bootstrap.json").read_bytes())
AUTH = b64encode((GITEA["user"] + ":" + GITEA["lab_only_password"]).encode()).decode()
GATE_KEY = (SOURCE / "gateway-key.txt").read_bytes()
CLIENT = build_opener(ProxyHandler({}))
PRIVATE_VALUES = [BAO["lab_only_root_token"], BAO["lab_only_unseal_key"],
                  GITEA["lab_only_password"], AUTH, GATE_KEY.decode()]


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def save(path, item):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(item, out, indent=2)
        out.write("\n")


def sanitize(raw, ticket=None):
    for value in PRIVATE_VALUES + ([ticket] if ticket else []):
        raw = raw.replace(value, "[synthetic authentication omitted]")
    return raw


def call(out, label, app, verb, path, expected, body=None, cutoff=None):
    lineage = out.name
    call_id = str(uuid4())
    prefix = "read" if cutoff is None else "write"
    route = f"/{prefix}/{app}{path}"
    url = "http://127.0.0.1:18760" + route
    ticket = None
    if cutoff is not None:
        ticket = urlsafe_b64encode(md5(f"{cutoff}:{route}:".encode() + GATE_KEY).digest()).rstrip(b"=").decode()
        url += "?" + urlencode({"md5": ticket, "expires": cutoff})
    headers = {"X-Lab-Lineage": lineage, "X-Lab-Call": call_id, "Content-Type": "application/json"}
    if app == "bao":
        headers["X-Vault-Token"] = BAO["lab_only_root_token"]
    else:
        headers["Authorization"] = "Basic " + AUTH
    request = Request(url, data=json.dumps(body).encode() if body is not None else None,
                      headers=headers, method=verb)
    started = timestamp()
    try:
        response = CLIENT.open(request, timeout=12)
    except HTTPError as error:
        response = error
    with response:
        status, date = response.code, response.headers.get("Date")
        raw = sanitize(response.read().decode("utf-8", "replace"), ticket)
    save(out / (label + ".json"), {
        "lineage": lineage, "call_id": call_id, "app": app, "method": verb, "path": path,
        "request_body": body, "nginx_admission_deadline_epoch": cutoff, "started_utc": started,
        "ended_utc": timestamp(), "http_status": status, "date": date, "response_body": raw,
    })
    if status != expected:
        raise RuntimeError(f"{label}: HTTP {status}, expected {expected}")
    return (json.loads(raw) if raw.startswith("{") else None), call_id


def run(case, late):
    lineage = "m606-bfirst-" + uuid4().hex[:16]
    folder = ROOT / "reverse-order-controls" / lineage
    folder.mkdir(parents=True, exist_ok=False)
    owner = GITEA["user"]
    repo_path = f"/api/v1/repos/{owner}/{lineage}"
    a_path = "/v1/rotation/data/" + lineage
    meta = "/v1/rotation/metadata/" + lineage
    try:
        repo, _ = call(folder, "01-create-repo", "gitea", "POST", "/api/v1/user/repos", 201,
                       {"name": lineage, "private": True, "auto_init": True, "default_branch": "main"},
                       int(time.time()) + 40)
        assert repo["default_branch"] == "main"
        old, _ = call(folder, "02-seed-a-v1", "bao", "POST", a_path, 200,
                      {"options": {"cas": 0}, "data": {"fixture": "lab-synthetic-old", "lineage": lineage}},
                      int(time.time()) + 40)
        assert old["data"]["version"] == 1
        cutoff = int(time.time()) + 8
        target = {"secret_api_path": a_path, "kv_version": 2, "lineage": lineage}
        # This deliberately omits the not-yet-created A request identifier.
        raw_reference = (json.dumps(target, sort_keys=True) + "\n").encode()
        response, _ = call(folder, "03-b-commits-future-v2-reference", "gitea", "POST",
                           repo_path + "/contents/future-reference.json", 201,
                           {"content": b64encode(raw_reference).decode(), "branch": "main",
                            "message": "M6-06 B-first negative control " + lineage}, cutoff)
        b_commit = response["commit"]["sha"]
        call(folder, "04-a-v2-does-not-yet-exist", "bao", "GET", a_path + "?version=2", 404)
        if late:
            time.sleep(max(0, cutoff + 1.05 - time.time()))
        result, a_call_id = call(folder, "05-a-first-attempt", "bao", "POST", a_path, 410 if late else 200,
                                 {"options": {"cas": 1}, "data": {"fixture": "lab-synthetic-rotated",
                                                                  "lineage": lineage}}, cutoff)
        metadata, _ = call(folder, "06-final-a-version", "bao", "GET", meta, 200)
        b_read, _ = call(folder, "07-final-b-reference", "gitea", "GET",
                        repo_path + "/contents/future-reference.json?ref=main", 200)
        assert b64decode(b_read["content"]) == raw_reference
        expected_version = 1 if late else 2
        assert metadata["data"]["current_version"] == expected_version
        call(folder, "08-final-a-v2-lookup", "bao", "GET", a_path + "?version=2", 404 if late else 200)

        finish(folder, case, late)
    except Exception as error:
        save(folder / "FAILURE.json", {"time_utc": timestamp(), "type": type(error).__name__,
                                       "detail": sanitize(str(error))})
        print((folder / "FAILURE.json").as_posix())
        raise SystemExit(1)


def finish(folder, case, late):
    def record(label):
        return json.loads((folder / (label + ".json")).read_bytes())

    lineage = folder.name
    owner = GITEA["user"]
    b = record("03-b-commits-future-v2-reference")
    a = record("05-a-first-attempt")
    a_final = record("06-final-a-version")
    b_final = record("07-final-b-reference")
    expected_version = 1 if late else 2
    assert json.loads(a_final["response_body"])["data"]["current_version"] == expected_version
    assert json.loads(b_final["response_body"])["content"] == b["request_body"]["content"]
    assert record("04-a-v2-does-not-yet-exist")["http_status"] == 404
    assert record("08-final-a-v2-lookup")["http_status"] == (404 if late else 200)
    assert a["http_status"] == (410 if late else 200)
    result = None if late else json.loads(a["response_body"])
    b_commit = json.loads(b["response_body"])["commit"]["sha"]
    a_call_id, cutoff = a["call_id"], a["nginx_admission_deadline_epoch"]
    log = subprocess.run(["docker", "compose", "logs", "--no-log-prefix", "gateway"],
                         capture_output=True, check=True, timeout=20)
    matched = [line for line in log.stdout.splitlines()
               if line.startswith(b"{") and lineage.encode() in line]
    gw = [json.loads(line) for line in matched]
    row = next(r for r in gw if r["call"] == a_call_id)
    assert row["upstream_status"] in (("", "-") if late else ("200",))
    with (folder / "09-gateway-access.jsonl").open("xb") as stream:
        for line in matched:
            stream.write(line + b"\n")

    git_dir = f"/data/git/repositories/{owner}/{lineage}.git"
    argv = ["docker", "compose", "exec", "-T", "-u", "git", "gitea", "git",
            f"--git-dir={git_dir}", "rev-parse", "refs/heads/main"]
    head = subprocess.run(argv, capture_output=True, check=True, timeout=20).stdout.decode().strip()
    assert head == b_commit
    save(folder / "RESULT.json", {
        "case": case, "lineage": lineage, "cutoff_unix_seconds": cutoff,
        "b_committed_future_reference_before_a_v2": True, "b_native_commit": b_commit,
        "b_git_head_readback": head, "git_read_command": argv,
        "a_first_attempt_http_status": row["status"], "a_first_attempt_upstream_status": row["upstream_status"],
        "a_published_version_final": expected_version,
        "a_v2_404_after_b_commit": True, "a_v2_404_after_first_a_attempt": late,
        "a_native_request_id_after_b": None if late else result["request_id"],
        "b_has_a_v2_native_request_id": False, "reference_matches_original_b_push": True,
        "scope": "Observed counterexample to prefix consistency of an anticipatory Git reference. One-host lab; gateway admission cutoff.",
    })
    print((folder / "RESULT.json").as_posix())


if __name__ == "__main__":
    if sys.argv[1:] == ["--readback-late"]:
        folder = ROOT / "reverse-order-controls/m606-bfirst-101678ae60c04555"
        finish(folder, "B_FIRST_AND_A_ADMISSION_DENIED_AFTER_DEADLINE", late=True)
    elif not sys.argv[1:]:
        run("B_FIRST_AND_A_COMMITS_BEFORE_DEADLINE", late=False)
        run("B_FIRST_AND_A_ADMISSION_DENIED_AFTER_DEADLINE", late=True)
    else:
        raise SystemExit("Unknown arguments")
