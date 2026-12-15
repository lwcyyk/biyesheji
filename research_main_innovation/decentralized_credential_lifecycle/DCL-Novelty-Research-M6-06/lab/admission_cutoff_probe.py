"""Measure where the existing lab admission cutoff applies using one synthetic KV write."""
from base64 import b64decode, b64encode, urlsafe_b64encode
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import md5
import json
from pathlib import Path
import subprocess
import sys
from threading import Event
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

LAB = Path(__file__).resolve().parent
APP = "gitea" if sys.argv[1:] == ["--gitea"] else "bao"
if sys.argv[1:] not in ([], ["--gitea"]):
    raise SystemExit("Usage: python admission_cutoff_probe.py [--gitea]")
LINEAGE = "m606-admitted-" + ("gitea-" if APP == "gitea" else "") + uuid4().hex[:16]
OUT = LAB / "evidence/dual-app/admission-cutoff" / LINEAGE
TOKEN = json.loads((LAB / "private/openbao-bootstrap.json").read_bytes())["lab_only_root_token"]
KEY = (LAB / "private/gateway-key.txt").read_bytes()
GITEA = json.loads((LAB / "private/gitea-bootstrap.json").read_bytes())
GITEA_AUTH = b64encode(f"{GITEA['user']}:{GITEA['lab_only_password']}".encode()).decode()
PATH = (f"/api/v1/repos/{GITEA['user']}/{LINEAGE}/contents/reference.json"
        if APP == "gitea" else "/v1/rotation/data/" + LINEAGE)
META = PATH + "?ref=main" if APP == "gitea" else "/v1/rotation/metadata/" + LINEAGE
BASE = "http://127.0.0.1:18760"
COMPOSE = ["docker", "compose"]
CLIENT = build_opener(ProxyHandler({}))
OUT.mkdir(parents=True, exist_ok=False)


def utc():
    return datetime.now(timezone.utc).isoformat()


def safe(raw, ticket=None):
    for value in (TOKEN, KEY.decode(), GITEA_AUTH, GITEA["lab_only_password"], ticket):
        if value:
            raw = raw.replace(value, "[fixture authentication omitted]")
    return raw


def save(label, data):
    with (OUT / (label + ".json")).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def shell(label, argv):
    started = utc()
    p = subprocess.run(argv, cwd=LAB, capture_output=True, timeout=15)
    output = safe(p.stdout.decode("utf-8", "replace")).strip()
    save(label, {
        "argv": argv, "started_utc": started, "ended_utc": utc(), "exit_code": p.returncode,
        "stdout": output, "stderr": safe(p.stderr.decode("utf-8", "replace")),
    })
    if p.returncode:
        raise RuntimeError(f"{label} exited {p.returncode}")
    return output


def clock(label):
    return int(shell(label, COMPOSE + ["exec", "-T", "gateway", "date", "+%s"]))


def request(label, method, path, deadline=None, payload=None, entered=None):
    route = ("/read/" if method == "GET" else "/write/") + APP + path
    url = BASE + route
    ticket = None
    if deadline is not None:
        ticket = urlsafe_b64encode(md5(f"{deadline}:{route}:".encode() + KEY).digest()).rstrip(b"=").decode()
        url += "?" + urlencode({"md5": ticket, "expires": deadline})
    call_id = str(uuid4())
    body = json.dumps(payload).encode() if payload is not None else None
    headers = {"X-Lab-Lineage": LINEAGE, "X-Lab-Call": call_id,
               "Content-Type": "application/json"}
    if APP == "bao":
        headers["X-Vault-Token"] = TOKEN
    else:
        headers["Authorization"] = "Basic " + GITEA_AUTH
    req = Request(url, data=body, method=method, headers=headers)
    started = utc()
    if entered:
        entered.set()
    try:
        r = CLIENT.open(req, timeout=27)
    except HTTPError as exc:
        r = exc
    with r:
        raw = safe(r.read().decode("utf-8", "replace"), ticket)
        row = {"method": method, "path": path, "cutoff": deadline, "payload": payload,
               "lineage": LINEAGE, "call_id": call_id, "started_utc": started, "ended_utc": utc(),
               "http_status": r.code, "date": r.headers.get("Date"), "response_body": raw}
    save(label, row)
    return row


def raw_log(command):
    return subprocess.run(command, cwd=LAB, capture_output=True, timeout=20, check=True).stdout.splitlines()


def check_and_save_bao_audit(native_id):
    stored = raw_log(COMPOSE + ["exec", "-T", "bao", "cat", "/openbao/data/m606-audit.jsonl"])
    audit = [line for line in stored if LINEAGE.encode() in line and native_id.encode() in line]
    records = [json.loads(line) for line in audit]
    assert {r["type"] for r in records} == {"request", "response"}
    assert all(r["request"]["id"] == native_id for r in records)
    assert all(TOKEN.encode() not in line and KEY not in line for line in audit)
    with (OUT / "openbao-audit.jsonl").open("xb") as f:
        for line in audit:
            f.write(line + b"\n")
    return records


def check_and_save_gateway(before_id, late_id, status):
    gateway = raw_log(COMPOSE + ["logs", "--no-log-prefix", "gateway"])
    rows = [line for line in gateway if line.startswith(b"{") and LINEAGE.encode() in line]
    data = {r["call"]: r for r in map(json.loads, rows)}
    assert data[before_id]["upstream_status"] == str(status)
    assert data[late_id]["upstream_status"] in ("", "-") and data[late_id]["status"] == 410
    with (OUT / "gateway-access.jsonl").open("xb") as f:
        for line in rows:
            f.write(line + b"\n")


def run():
    cid = shell("01-app-container", COMPOSE + ["ps", "-q", APP])
    if APP == "gitea":
        prepare_deadline = clock("00-gateway-clock") + 40
        preparation = request("00-prepare-private-fixture", "POST", "/api/v1/user/repos", prepare_deadline, {
            "name": LINEAGE, "private": True, "auto_init": True, "default_branch": "main"})
        assert preparation["http_status"] == 201
        assert json.loads(preparation["response_body"])["default_branch"] == "main"
    state = ["docker", "inspect", cid, "--format", "{{.State.Running}} {{.State.Paused}}"]
    assert shell("02-initial-state", state) == "true false"
    assert request("03-initial-missing", "GET", META)["http_status"] == 404
    with ThreadPoolExecutor(max_workers=1) as executor:
        shell("04-pause", ["docker", "pause", cid])
        try:
            assert shell("05-paused-state", state) == "true true"
            gateway_now = clock("06-gateway-clock-start")
            deadline = gateway_now + 8
            entered = Event()
            fixture = (json.dumps({"fixture": "m606-synthetic-delayed-admission-test", "lineage": LINEAGE})+"\n").encode()
            if APP == "gitea":
                write = {"content": b64encode(fixture).decode(), "branch": "main", "message": LINEAGE}
            else:
                write = {"options": {"cas": 0}, "data": json.loads(fixture)}
            before = executor.submit(request, "09-admitted-write", "POST", PATH, deadline, write, entered)
            assert entered.wait(timeout=3)
            time.sleep(2)
            assert not before.done(), "Upstream is expected to remain paused"
            save("07-inflight-with-app-paused", {"observed_utc": utc(), "future_pending": True, "gateway_cutoff_epoch": deadline})
            while (current := clock("08-cutoff-clock-" + str(time.time_ns()))) <= deadline:
                if before.done():
                    raise RuntimeError("HTTP call ended unexpectedly while backend was paused")
                time.sleep(max(0.3, min(6, deadline + 1 - current)))
            assert not before.done()
        finally:
            shell("08-app-resume", ["docker", "unpause", cid])
        assert shell("08-app-resumed-state", state) == "true false"
        admitted = before.result(timeout=20)

    expected = 201 if APP == "gitea" else 200
    assert admitted["http_status"] == expected
    assert int(datetime.fromisoformat(admitted["started_utc"]).timestamp()) < deadline
    assert int(parsedate_to_datetime(admitted["date"]).timestamp()) > deadline
    obj = json.loads(admitted["response_body"])
    if APP == "gitea":
        native_id = obj["commit"]["sha"]
        late_payload = {
            "sha": obj["content"]["sha"], "branch": "main", "message": "Late same-path control",
            "content": b64encode(b'{"fixture":"late control"}\n').decode(),
        }
        late = request("10-after-cutoff-control", "PUT", PATH, deadline, late_payload)
    else:
        native_id = obj["request_id"]
        assert obj["data"]["version"] == 1
        late = request("10-after-cutoff-control", "POST", PATH, deadline, {
            "options": {"cas": 1}, "data": {"fixture": "m606-synthetic-late-control", "lineage": LINEAGE}})
    assert late["http_status"] == 410
    read = request("11-final-metadata", "GET", META)
    assert read["http_status"] == 200
    readback = json.loads(read["response_body"])
    check_and_save_gateway(admitted["call_id"], late["call_id"], expected)
    if APP == "gitea":
        gitdir = f"/data/git/repositories/{GITEA['user']}/{LINEAGE}.git"
        head = shell("12-git-head-and-commit-time", COMPOSE + ["exec", "-T", "-u", "git", "gitea",
                     "git", "--git-dir=" + gitdir, "log", "-1", "--format=%H %ct", "refs/heads/main"])
        got, ts = head.split()
        assert got == native_id and readback["last_commit_sha"] == got
        assert b64decode(readback["content"]) == fixture
        assert int(ts) > deadline
        evidence = {"gitea_native_commit": native_id, "git_commit_epoch": int(ts),
                    "branch_matches_commit": True, "payload_matches_request": True}
    else:
        assert readback["data"]["current_version"] == 1
        events = check_and_save_bao_audit(native_id)
        at = {r["type"]:r["time"] for r in events}
        assert all(int(datetime.fromisoformat(stamp).timestamp()) > deadline for stamp in at.values())
        evidence = {"native_request_id": native_id, "native_audit_timestamp": at,
                    "native_request_and_response_both_after_cutoff": True,
                    "native_state_readback_version": 1}
    save("RESULT", {
        "scope": "Stock gateway admission and stock native commit under a reversible local service delay",
        "app": APP, "lineage": LINEAGE, "deadline_epoch": deadline,
        "last_gateway_clock_before_unpause_epoch": current, "pause_reverted": True,
        "pre_cutoff_request_upstream_http": expected, "same_endpoint_late_control_rejected": 410,
        "late_control_reached_upstream": False, "native_submit_time_fence_demonstrated": False,
        **evidence,
    })
    print((OUT / "RESULT.json").relative_to(LAB))


if __name__ == "__main__":
    try:
        run()
    except Exception as error:
        save("FAILURE", {"type": type(error).__name__, "detail": safe(str(error)), "time_utc": utc()})
        raise
