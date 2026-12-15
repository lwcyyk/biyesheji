"""Collect stock OpenBao Transit and Gitea commit-verification evidence on loopback."""
from base64 import b64decode, b64encode, urlsafe_b64encode
from datetime import datetime, timezone
from hashlib import md5, sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa
from cryptography.hazmat.primitives.serialization import pkcs7

LAB = Path(__file__).resolve().parent
os.chdir(LAB)
TRUST = Path("evidence/trust")
PRIVATE = Path("private")
FIXTURE = "peer-verification-" + uuid4().hex[:12]
OUTPUT = TRUST / "native-manifest-verification" / FIXTURE
WORK = PRIVATE / FIXTURE
OUTPUT.mkdir(parents=True, exist_ok=False)
WORK.mkdir(exist_ok=False)
NOW = lambda: datetime.now(timezone.utc).isoformat()
BAO = json.loads((PRIVATE / "openbao-bootstrap.json").read_bytes())
GITEA = json.loads((PRIVATE / "gitea-bootstrap.json").read_bytes())
BASIC = b64encode(f"{GITEA['user']}:{GITEA['lab_only_password']}".encode()).decode()
GATE_KEY = (PRIVATE / "gateway-key.txt").read_bytes()
SECRETS = [BAO["lab_only_root_token"], BAO["lab_only_unseal_key"],
           GITEA["lab_only_password"], BASIC, GATE_KEY.decode()]
OPENER = build_opener(ProxyHandler({}))


def clean(raw):
    for secret in SECRETS:
        raw = raw.replace(secret, "[lab credential omitted]")
    return raw


def record(name, doc):
    with (OUTPUT / name).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(doc, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def cli(args, cwd=LAB, command_input=None):
    outcome = subprocess.run(args, cwd=cwd, input=command_input, capture_output=True, timeout=45)
    if outcome.returncode:
        raise RuntimeError(f"{args[0]} exit {outcome.returncode}: "
                           + clean(outcome.stderr.decode("utf-8", "replace"))[-2500:])
    return outcome.stdout


def api(label, app, method, path, body=None, expected=(200,)):
    call_id = str(uuid4())
    route = ("/read/" if method == "GET" else "/write/") + app + path
    parts = route.split("?", 1)
    url = "http://127.0.0.1:18760" + route
    expiry = None
    if method != "GET":
        assert len(parts) == 1
        expiry = int(time.time()) + 45
        ticket = urlsafe_b64encode(md5(f"{expiry}:{route}:".encode() + GATE_KEY).digest()).rstrip(b"=").decode()
        url += "?" + urlencode({"md5": ticket, "expires": expiry})
        SECRETS.append(ticket)

    headers = {"X-Lab-Lineage": FIXTURE, "X-Lab-Call": call_id}
    if app == "bao":
        headers["X-Vault-Token"] = BAO["lab_only_root_token"]
    else:
        headers["Authorization"] = "Basic " + BASIC
    payload = json.dumps(body).encode() if body is not None else None
    if payload is not None:
        headers["Content-Type"] = "application/json"
    begin = NOW()
    req = Request(url, data=payload, headers=headers, method=method)
    try:
        response = OPENER.open(req, timeout=15)
    except HTTPError as exc:
        response = exc
    with response:
        status = response.code
        raw = clean(response.read().decode("utf-8", "replace"))
        date = response.headers.get("Date")
    record(label + ".json", {
        "lineage": FIXTURE, "call_id": call_id, "started_utc": begin, "ended_utc": NOW(),
        "app": app, "method": method, "path": path, "request_body": body,
        "nginx_ticket_expiry": expiry, "response_status": status, "date": date,
        "response_body": raw})
    if status not in expected:
        raise RuntimeError(f"{label}: HTTP {status}, expected {expected}")
    return json.loads(raw) if raw else {}


def run():
    root_file = TRUST / "root.pem"
    epoch_file = TRUST / "manifest-epoch2.json"
    epoch = epoch_file.read_bytes()
    root = x509.load_pem_x509_certificate(root_file.read_bytes())
    env = serialization.load_pem_private_key(
        (PRIVATE / "pki/offline-root.key").read_bytes(),
        (PRIVATE / "pki/offline-passphrase.txt").read_bytes(),
    )
    gitea_fixture = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    gitea_pub = gitea_fixture.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    bao_fixture, wrong_fixture = (ed25519.Ed25519PrivateKey.generate() for _ in range(2))
    ssh_keys = []
    for label, key in [("bao-signing", bao_fixture), ("unregistered-control", wrong_fixture)]:
        key_file = WORK / label
        key_file.write_bytes(key.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.OpenSSH, serialization.NoEncryption()
        ))
        pub_bytes = key.public_key().public_bytes(
            serialization.Encoding.OpenSSH, serialization.PublicFormat.OpenSSH
        )
        (OUTPUT / (label + ".pub")).write_bytes(pub_bytes + b"\n")
        ssh_keys.append(key_file)
    (OUTPUT / "gitea-signing.pem").write_bytes(gitea_pub)

    relation = {
        "scope": "LAB_ONLY_TRUST_ANCHOR",
        "note": "Offline lab enrollment of fixture signers, separate from leaf TLS keys; no service signing claim.",
        "epoch": 2,
        "epoch_manifest_sha256": sha256(epoch).hexdigest(),
        "source_image_identities": json.loads(epoch)["applications"],
        "roles": [
            {"represents": "bao.m606.test", "format": "Git SSH Ed25519", "verifier": "Gitea account key",
             "public_key_file": "bao-signing.pub",
             "public_key_file_sha256": sha256((OUTPUT / "bao-signing.pub").read_bytes()).hexdigest()},
            {"represents": "gitea.m606.test", "format": "RSA PKCS#1 v1.5 SHA-256",
             "verifier": "OpenBao Transit public key import", "public_key_file": "gitea-signing.pem",
             "public_key_file_sha256": sha256(gitea_pub).hexdigest()},
        ],
    }
    record("enrollment.json", relation)
    enroll_file = OUTPUT / "enrollment.json"
    signing_options = [pkcs7.PKCS7Options.DetachedSignature, pkcs7.PKCS7Options.Binary]
    enrollment_signature = pkcs7.PKCS7SignatureBuilder().set_data(enroll_file.read_bytes()).add_signer(
        root, env, hashes.SHA256()).sign(serialization.Encoding.DER, signing_options)
    binding_file = OUTPUT / "enrollment.p7s"
    binding_file.write_bytes(enrollment_signature)

    enrollment_checks = []
    cms = ["openssl", "cms", "-verify", "-binary", "-inform", "DER", "-purpose", "any",
           "-in", str(binding_file.resolve()), "-content", str(enroll_file.resolve()),
           "-out", os.devnull, "-no-CApath", "-no-CAstore"]
    for app in ["bao", "gitea"]:
        empty = WORK / (app + "-empty-verifier")
        empty.mkdir()
        for trust in [True, False]:
            status = subprocess.run(cms + (["-CAfile", str(root_file.resolve())] if trust else ["-no-CAfile"]),
                                    cwd=empty, capture_output=True, timeout=15)
            enrollment_checks.append({
                "verifier_context": empty.name, "files_in_working_dir": len(list(empty.iterdir())),
                "root_available": trust, "openssl_exit": status.returncode,
                "stderr": clean(status.stderr.decode("utf-8", "replace")),
            })
    record("offline-enrollment-verification.json", enrollment_checks)
    assert all((row["openssl_exit"] == 0) == row["root_available"] for row in enrollment_checks)

    rsa_signature = gitea_fixture.sign(epoch, padding.PKCS1v15(), hashes.SHA256())
    (OUTPUT / "manifest-epoch2.rsa-sig").write_bytes(rsa_signature)
    mount = "/v1/" + FIXTURE
    api("01-bao-create-transit", "bao", "POST", "/v1/sys/mounts/" + FIXTURE,
        {"type": "transit", "description": "M6-06 public fixture signature verification"}, expected=(204,))
    role = "/keys/gitea-fixture"
    api("02-bao-read-before-import", "bao", "GET", mount + role, expected=(404,))
    api("03-bao-import-public", "bao", "POST", mount + role + "/import",
        {"type": "rsa-2048", "public_key": gitea_pub.decode()}, expected=(204, 200))
    imported = api("04-bao-read-public", "bao", "GET", mount + role)
    assert imported["data"]["keys"]["1"]["public_key"].strip() == gitea_pub.decode().strip()
    verify_body = {"input": b64encode(epoch).decode(), "signature": "vault:v1:" + b64encode(rsa_signature).decode(),
                   "signature_algorithm": "pkcs1v15"}
    verify = mount + "/verify/gitea-fixture/sha2-256"
    positive = api("05-bao-verify-exact", "bao", "POST", verify, verify_body)
    assert positive["data"]["valid"] is True
    altered = (TRUST / "manifest-bad-signature-input.json").read_bytes()
    assert altered != epoch
    wrong = api("06-bao-verify-altered", "bao", "POST", verify,
                dict(verify_body, input=b64encode(altered).decode()))
    assert wrong["data"]["valid"] is False

    user = GITEA["user"]
    repo = "/api/v1/repos/" + user + "/" + FIXTURE
    # Branch is empty at this point. Neither of the generated SSH keys is enrolled.
    api("07-gitea-create-repo", "gitea", "POST", "/api/v1/user/repos",
        {"name": FIXTURE, "private": True, "auto_init": False}, expected=(201,))
    keys = api("08-gitea-list-keys-before", "gitea", "GET", "/api/v1/user/keys")
    public_line = (OUTPUT / "bao-signing.pub").read_text().strip()
    assert all(key["key"].split()[:2] != public_line.split()[:2] for key in keys)
    key = api("09-gitea-enroll-public", "gitea", "POST", "/api/v1/user/keys",
              {"title": FIXTURE, "key": public_line}, expected=(201,))
    assert key["key"].split()[:2] == public_line.split()[:2]

    git_repo = WORK / "repo"
    git_repo.mkdir()
    git = lambda *args: cli(["git", *args], cwd=git_repo)
    env_vars = ["GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM"]
    os.environ.update({env_vars[0]: os.devnull, env_vars[1]: "1"})
    git("init", "--template=", "-b", "main")
    git("config", "core.autocrlf", "false")
    git("config", "user.name", user)
    git("config", "user.email", user + "@example.invalid")
    git("config", "gpg.format", "ssh")
    git_program = Path(shutil.which("git")).resolve().parents[1] / "usr/bin/ssh-keygen.exe"
    if git_program.exists():
        git("config", "gpg.ssh.program", git_program.as_posix())
    (git_repo / "manifest-epoch2.json").write_bytes(epoch)
    git("add", "--", "manifest-epoch2.json")
    git("-c", "user.signingkey=" + ssh_keys[0].resolve().as_posix(),
        "commit", "-S", "-m", "M6-06 exact epoch 2 fixture")
    good_ref = git("rev-parse", "HEAD").decode().strip()
    git("-c", "user.signingkey=" + ssh_keys[1].resolve().as_posix(),
        "commit", "--allow-empty", "-S", "-m", "M6-06 unregistered signer negative control")
    bad_ref = git("rev-parse", "HEAD").decode().strip()
    assert git("rev-parse", good_ref + "^{tree}") == git("rev-parse", bad_ref + "^{tree}")
    bundle = OUTPUT / "signed-commits.bundle"
    git("bundle", "create", str(bundle.resolve()), "main")
    git("bundle", "verify", str(bundle.resolve()))
    container_bundle = "/tmp/" + FIXTURE + ".bundle"
    cli(["docker", "compose", "cp", str(bundle.resolve()), "gitea:" + container_bundle])
    # The standard Git smart HTTPS receiver applies Gitea's normal repository checks.
    # Test-only auth travels through stdin, never Docker exec argv or exported evidence.
    push_script = (
        "set -eu\n"
        "git init --bare /tmp/" + FIXTURE + "\n"
        "cd /tmp/" + FIXTURE + "\n"
        "git fetch " + container_bundle + " refs/heads/main:refs/heads/main\n"
        "export GIT_TERMINAL_PROMPT=0 GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=http.extraHeader\n"
        "export GIT_CONFIG_VALUE_0='Authorization: Basic " + BASIC + "'\n"
        "git -c http.sslCAInfo=/m606-tls/root.pem push "
        "https://127.0.0.1:3000/" + user + "/" + FIXTURE + ".git refs/heads/main:refs/heads/main\n"
    )
    push_result = subprocess.run(["docker", "compose", "exec", "-T", "gitea", "sh", "-s"],
                                 input=push_script.encode(), capture_output=True, timeout=45)
    record("10-gitea-smart-https-push.json", {
        "returncode": push_result.returncode, "stdout": clean(push_result.stdout.decode("utf-8", "replace")),
        "stderr": clean(push_result.stderr.decode("utf-8", "replace")), "tls_verify": True,
        "lab_container_endpoint": "https://127.0.0.1:3000/" + user + "/" + FIXTURE + ".git",
    })
    if push_result.returncode:
        raise RuntimeError("Gitea push did not complete. See saved response.")
    commits = []
    for label, ref in [("11-gitea-enrolled", good_ref), ("12-gitea-unregistered", bad_ref)]:
        result = api(label, "gitea", "GET", repo + "/git/commits/" + ref + "?verification=true&files=false")
        verification = result.get("verification") or result["commit"]["verification"]
        assert result["sha"] == ref
        commits.append(verification)
    written = api("13-gitea-read-exact-blob", "gitea", "GET",
                  repo + "/contents/manifest-epoch2.json?ref=" + good_ref)
    assert b64decode(written["content"]) == epoch
    assert commits[0]["verified"] is True and commits[1]["verified"] is False
    record("RESULT.json", {
        "scope": "LAB_ONLY_TRUST_ANCHOR",
        "lineage": FIXTURE, "manifest_epoch": 2, "manifest_sha256": sha256(epoch).hexdigest(),
        "openbao_transit_correct_signature": positive["data"]["valid"],
        "openbao_transit_altered_signature_input": wrong["data"]["valid"],
        "openbao_positive_native_request_id": positive["request_id"],
        "openbao_altered_native_request_id": wrong["request_id"],
        "gitea_verified_commit": good_ref, "gitea_unregistered_signature_commit": bad_ref,
        "gitea_verified": commits[0]["verified"], "gitea_unregistered_verified": commits[1]["verified"],
        "gitea_negative_reason": commits[1]["reason"], "exact_epoch2_bytes_at_verified_git_commit": True,
        "same_tree_in_git_positive_and_negative_cases": True,
        "business_startup_consumed_CMS": False, "native_rollback_policy_exercised": False,
        "same_epoch2_bytes_verified_in_distinct_signature_envelopes": True,
        "signers_generated_offline_for_the_fixture": True, "native_registration_required": True,
        "native_API_verification_on_live_existing_instances": True,
    })
    print(f"{OUTPUT.as_posix()}/RESULT.json")


if __name__ == "__main__":
    try:
        run()
    except Exception as error:
        record("FAILURE.json", {"lineage": FIXTURE, "time_utc": NOW(),
                                "error_type": type(error).__name__, "message": clean(str(error)),
                                "failure_line": __import__("traceback").extract_tb(error.__traceback__)[-1].lineno})
        print(f"{OUTPUT.as_posix()}/FAILURE.json")
        raise SystemExit(1)
