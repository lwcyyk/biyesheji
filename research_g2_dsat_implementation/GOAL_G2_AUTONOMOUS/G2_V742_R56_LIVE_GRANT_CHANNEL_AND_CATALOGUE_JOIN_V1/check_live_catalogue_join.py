"""Drive the shared-source verifier through an independent ordinary fixture issuer."""

import _winapi as win
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V739 = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1"
V740 = ROOT / "G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1"
V741 = ROOT / "G2_V741_R56_SHARED_IMAGE_CERTIFICATE_JOIN_V1"
ROLES = ("ROOT", "H", "L", "W")
CAP = 65536
ATTEMPT = "742".rjust(64, "0")


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, "LIVE_JOIN_SOURCE_DIGEST")
    return raw


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def save(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")


def basis():
    pinned(V739 / "observe_role_prefix.py", "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba")
    pinned(V740 / "check_shared_image_custody.py", "a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c")
    prior = runpy.run_path(str(V739 / "observe_role_prefix.py"))
    held = runpy.run_path(str(V740 / "check_shared_image_custody.py"))
    source = json.loads(pinned(V739 / "census_read_floor.actual.json",
                              "c3a90f3fbafc33efda6f01000ae02f43d0033aedacfedb12eeda31e21ee785bf"))
    seeds = json.loads(pinned(V740 / "shared_image_custody.actual.json",
                             "2b424c47b4b533ac543c0f9a635bd4ee0f08209207ef150d3c5f5f33d5a7f659"))
    rows = [{key: item[key] for key in ("path", "identity", "bytes", "sha256")} for item in seeds["holders"]]
    require(seeds["state"] == "PASS_SHARED_HOLDER_17_MAPPED_IMAGES_FOUR_PREFIXES_ONLY" and len(rows) == 17,
            "LIVE_JOIN_REFERENCE_SET")
    return prior, held, source, rows


def certificate(source, role):
    name = role if role in ("ROOT", "H") else "inner_L_W"
    keys = source["catalogues_under_observed_prefix_assumption"][name]["keys"]
    rows = [{field: source["sources"][key][field] for field in ("path", "identity", "bytes", "sha256")} for key in keys]
    body = wire(rows)
    return {"path": str(HERE / ("INERT_FIXTURE_CERT_" + name + ".json")), "bytes": len(body),
            "sha256": sha256(body).hexdigest()}, body


def live(prior, value):
    result = prior["birth"](value)
    require(result.pop("exited") == "0" and prior["wait"](value, 0) == 258, "LIVE_JOIN_ORIGINAL_LIVE")
    return result


def issuer(original_holder):
    prior, _, source, rows = basis()
    issuer_birth = live(prior, win.GetCurrentProcess())
    holder_birth = live(prior, original_holder)
    try:
        for _ in range(5):
            line = sys.stdin.buffer.readline(16385)
            require(0 < len(line) <= 16384 and line.endswith(b"\n"), "LIVE_JOIN_ISSUER_INPUT")
            data = json.loads(line)
            process, writer = data["recipient_original"], data["writer"]
            message = {"state": "FIXTURE_RECIPIENT_ORIGINAL_REJECTED", "issuer": issuer_birth}
            try:
                offer = data["offer"].encode("ascii")
                grant = json.loads(offer)
                require(grant["schema"] == "r56-shared-runtime-images/1" and grant["attempt"] == ATTEMPT
                        and grant["role"] in ROLES and grant["holder"] == holder_birth
                        and grant["files"] == rows and grant["certificate"] == certificate(source, grant["role"])[0],
                        "LIVE_JOIN_ISSUER_FIXED_SCOPE")
                actual = live(prior, process)
                if actual == grant["recipient"]:
                    require(live(prior, original_holder) == holder_birth and live(prior, process) == actual,
                            "LIVE_JOIN_ISSUER_ORIGINAL_CHANGED")
                    message.update(state="FIXTURE_SCOPE_AUTHORIZED", offer_sha256=sha256(offer).hexdigest())
                frame = wire(message) + b"\n"
                require(len(frame) <= 4096 and win.WriteFile(writer, frame) == (len(frame), 0), "LIVE_JOIN_ISSUER_SINGLE_WRITE")
            finally:
                win.CloseHandle(writer)
                win.CloseHandle(process)
            print(json.dumps({"role": grant["role"], "actual_recipient": actual, "offered_recipient": grant["recipient"],
                              "response": message, "writer_closed": True}), flush=True)
        require(sys.stdin.buffer.read(1) == b"X", "LIVE_JOIN_ISSUER_RELEASE")
    finally:
        win.CloseHandle(original_holder)


def bootstrap(prior):
    guard = pinned(V741 / "shared_runtime_catalogue.py", "221e0bc436d4dcfe6b35aa064ba033caf7792d4fdec1d44337989c7cb07534d0").decode("utf-8")
    mapper = pinned(V740 / "held_image_consumer.py", "6f100e13acede1446f735fad510270344037ac9283126affeda4dd51e0cf4c3a").decode("utf-8")
    fragment = (HERE / "recipient_fragment.py.txt").read_text(encoding="utf-8")
    literal = "payload = {'phase':'PREFIX_READY'"
    original = prior["PREFIX"]
    require(original.count(literal) == 1, "LIVE_JOIN_PREFIX_ANCHOR")
    current = original.replace(literal, guard + "\n" + mapper + "\n" + fragment + "\n" + literal)
    current = current.replace("'named_loader_charge':charge", "'join':joined, 'named_loader_charge':charge", 1)
    return current + "\nif not accepted: raise SystemExit(2)\n"


def duplicate(destination, value, access, inheritable):
    own = win.GetCurrentProcess()
    return win.DuplicateHandle(own, value, destination, access, inheritable, 0)


def run_role(ctx, role, stale):
    prior, source, rows, originals, launcher, issuer_birth, holder_birth, script = ctx
    owner = win.GetCurrentProcess()
    auth_read, auth_write = win.CreatePipe(None, 4096)
    with ExitStack() as pipes, ExitStack() as inherited:
        pipes.callback(win.CloseHandle, auth_read)
        pipes.callback(win.CloseHandle, auth_write)

        def pass_copy(local, access):
            value = duplicate(owner, local, access, True)
            inherited.callback(win.CloseHandle, value)
            return value

        offered = [{**row, "handle": pass_copy(originals[row["identity"]], 0x120089)} for row in rows]
        holder_copy = pass_copy(owner, 0x101000)
        issuer_copy = pass_copy(int(launcher._handle), 0x101000)
        auth_copy = pass_copy(auth_read, 0x120089)
        copies = [row["handle"] for row in offered] + [holder_copy, issuer_copy, auth_copy]
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": copies})
        python = prior["PYTHON"]
        args = [str(python), "-I", "-S", "-B", "-u", "-X", "utf8", "-c", script, role,
                str(prior["LOADER"]), str(prior["LOADER_BYTES"]), prior["LOADER_SHA"]]
        p = subprocess.Popen(args, startupinfo=startup, close_fds=True, creationflags=8, cwd=str(python.parent),
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        started = live(prior, int(p._handle))
        require(live(prior, int(launcher._handle)) == issuer_birth, "LIVE_JOIN_ISSUER_ORIGINAL")
        receiver = duplicate(int(launcher._handle), int(p._handle), 0x101000, False)
        # Pipes grant GENERIC_WRITE; no source or process mutation rights are handed to a role.
        writer = duplicate(int(launcher._handle), auth_write, 0x120116, False)
    # Both local endpoints and launch copies are now closed. Only the issuer holds this writer.
    cert, catalogue = certificate(source, role)
    claimant = {**started, "created": str(int(started["created"]) + int(stale))}
    grant = {"schema": "r56-shared-runtime-images/1", "role": role, "attempt": ATTEMPT,
             "certificate": cert, "holder": holder_birth, "recipient": claimant, "files": rows}
    offer = wire(grant).decode("ascii")
    request = wire({"offer": offer, "certificate": cert, "catalogue_wire": catalogue.decode("ascii"), "attempt": ATTEMPT,
                    "shared_sources": offered, "issuer": issuer_birth, "issuer_original": issuer_copy,
                    "holder_handle": holder_copy, "authority_reader": auth_copy}) + b"\n"
    issuance = wire({"offer": offer, "recipient_original": receiver, "writer": writer}) + b"\n"
    require(len(request) <= CAP and len(issuance) <= 16384, "LIVE_JOIN_OUTER_FRAME_WIDTH")
    first, joined, issue = b"", None, None
    with ThreadPoolExecutor(max_workers=2) as threads:
        ready = threads.submit(p.stdout.readline, CAP + 1)
        errors = threads.submit(prior["peek_read"], p.stderr)
        try:
            require(launcher.stdin.write(issuance) == len(issuance), "LIVE_JOIN_ISSUER_FRAME_SHORT")
            launcher.stdin.flush()
            require(p.stdin.write(request) == len(request), "LIVE_JOIN_RECIPIENT_FRAME_SHORT")
            p.stdin.flush()
            first = ready.result(timeout=9)
            require(0 < len(first) <= CAP, "LIVE_JOIN_ROLE_READY_WIDTH")
            payload = json.loads(first)
            require(payload["role"] == role and payload["formal_loader_enabled"] is False, "LIVE_JOIN_ROLE_SCOPE")
            joined = payload["join"]
            require(joined["accepted"] is (not stale) and live(prior, int(p._handle)) == started, "LIVE_JOIN_ACTUAL_AUTHORIZATION")
            require(p.stdin.write(b"X") == 1, "LIVE_JOIN_RELEASE_SHORT")
        except Exception as error:
            issue = type(error).__name__ + ":" + str(error)[:256]
        finally:
            p.stdin.close()
        p.wait(timeout=9)
        if not first:
            first = ready.result(timeout=2)
        tail = prior["peek_read"](p.stdout)
        stderr = errors.result(timeout=2)
    stopped = prior["birth"](int(p._handle))
    require(stopped["pid"] == started["pid"] and stopped["created"] == started["created"]
            and int(stopped["exited"]) > int(started["created"]) and prior["wait"](int(p._handle), 0) == 0,
            "LIVE_JOIN_TRUE_TERMINAL")
    p._handle.Close()
    p.stdout.close()
    p.stderr.close()
    passed = issue is None and not tail and not stderr and p.returncode == (2 if stale else 0)
    return {"state": "PASS_ROLE_JOIN_CONTROL" if passed else "UNKNOWN_NO_RETRY", "role": role, "stale_control": stale,
            "birth": started, "terminal": stopped, "exit_code": p.returncode, "issue": issue,
            "original_close_returned": True, "stdout_EOF": True, "stderr_EOF": True,
            "stdout_base64": base64.b64encode(first + tail).decode("ascii"),
            "stderr_base64": base64.b64encode(stderr).decode("ascii"), "join": joined,
            "input_write_requests": len(request) + len(issuance)}


def main():
    prior, held, source, rows = basis()
    output = HERE / "live_catalogue_join.actual.json"
    require(not output.exists(), "LIVE_JOIN_ALREADY_RECORDED")
    save(HERE / "fixture.intent.json", {"scope": "ordinary holder, fixture issuer, V619 prefixes only", "formal_starts": 0,
                                        "automatic_retries": 0})
    owner = win.GetCurrentProcess()
    holder = live(prior, owner)
    script = bootstrap(prior)
    compile(script, "<v742 recipient>", "exec")
    roles = []
    originals = {}
    holder_reads = 0
    with ExitStack() as sources:
        for row in rows:
            fd, handle = held["original_source"](sources, row["path"])
            result, meter = held["check_body"](fd, handle, row)
            originals[result["identity"]] = handle
            holder_reads += meter["body_and_EOF_requested"]
        holder_query = duplicate(owner, owner, 0x101000, True)
        try:
            startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [holder_query]})
            launcher = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__)),
                                         "--issuer", str(holder_query)], startupinfo=startup, close_fds=True,
                                        creationflags=8, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        finally:
            win.CloseHandle(holder_query)
        issuer_birth = live(prior, int(launcher._handle))
        context = (prior, source, rows, originals, launcher, issuer_birth, holder, script)
        try:
            for role in ROLES:
                roles.append(run_role(context, role, False))
            roles.append(run_role(context, "W", True))
            issuer_stdout, issuer_stderr = launcher.communicate(input=b"X", timeout=12)
            issuer_terminal = prior["birth"](int(launcher._handle))
            require(issuer_terminal["pid"] == issuer_birth["pid"] and issuer_terminal["created"] == issuer_birth["created"]
                    and prior["wait"](int(launcher._handle), 0) == 0, "LIVE_JOIN_ISSUER_TRUE_TERMINAL")
            require(launcher.returncode == 0 and not issuer_stderr and len(issuer_stdout) <= CAP, "LIVE_JOIN_ISSUER_TERMINAL_STREAMS")
        finally:
            if launcher.poll() is not None:
                launcher._handle.Close()
        for row in rows:
            require(held["file_id"](originals[row["identity"]]) == row["identity"], "LIVE_JOIN_HELD_TERMINAL")
    receipts = [json.loads(line) for line in issuer_stdout.splitlines()]
    require(len(receipts) == len(roles) == 5, "LIVE_JOIN_ISSUER_RECEIPT_COUNT")
    for role, receipt in zip(roles, receipts, strict=True):
        require(role["role"] == receipt["role"] and receipt["writer_closed"], "LIVE_JOIN_RECEIPT_ROLE")
        if role["join"] is not None:
            require(role["join"]["issuer_digest"] == receipt["response"].get("offer_sha256"), "LIVE_JOIN_RECEIPT_DIGEST")
    passed = all(row["state"] == "PASS_ROLE_JOIN_CONTROL" for row in roles)
    payload = {"state": "PASS_ABSOLUTE_ORIGINAL_GRANT_CHANNEL_FIXTURE_ONLY" if passed else "UNKNOWN_NO_RETRY",
               "issuer": {"birth": issuer_birth, "terminal": issuer_terminal, "original_closed": True,
                          "stdout_EOF": True, "stderr_EOF": True, "exit_code": launcher.returncode,
                          "stdout_base64": base64.b64encode(issuer_stdout).decode("ascii"), "receipts": receipts},
               "holder": holder, "holder_sources_closed": True, "holder_body_and_EOF_requested": holder_reads,
               "roles": roles, "actual_fixture_processes": 1 + len(roles), "formal_R56_starts": 0,
               "protected_writes": 0, "automatic_retries": 0}
    save(output, payload)
    print(json.dumps({"state": payload["state"], "role_statuses": [row["state"] for row in roles]}, ensure_ascii=False))
    if not passed:
        raise SystemExit(2)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--issuer":
        issuer(int(sys.argv[2]))
    else:
        require(len(sys.argv) == 1, "LIVE_JOIN_ARGUMENTS")
        main()
