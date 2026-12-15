"""Stock publisher availability and cold verifier experiment on the M6-06 private network."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import time
from uuid import uuid4

LAB = Path(__file__).resolve().parent
TRUST = LAB / "evidence/trust"
OUT = TRUST / "authority-availability"
COMPOSE = ["docker", "compose", "-f", "compose.yaml", "-f", "conf/gitea-manifest-trust.yaml",
           "-f", "conf/authority-compose.yaml"]
SERVICE = "m606-authority"
IMAGE = "sha256:209331cfcaec00da781f5b8a38e0d1c0abd00cb2b51e6ad385a30abbbdb04e15"


def now():
    return datetime.now(timezone.utc).isoformat()


def save(label, body):
    with (OUT / (label + ".json")).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(body, f, indent=2)
        f.write("\n")


def run(argv, timeout=24, cwd=LAB):
    started = now()
    child = subprocess.run(argv, capture_output=True, timeout=timeout, cwd=cwd)
    return child, {
        "argv": [str(arg) for arg in argv],
        "started_utc": started,
        "ended_utc": now(),
        "exit_code": child.returncode,
        "stderr": child.stderr.decode("utf-8", "replace"),
    }


def shell_record(label, argv):
    child, row = run(argv)
    row["stdout"] = child.stdout.decode("utf-8", "replace")
    save(label, row)
    if child.returncode:
        raise RuntimeError(f"{label} exited {child.returncode}")
    return row["stdout"].strip()


def fetch(app, phase, filename, allow_failure=False):
    url = "https://m606-authority:8443/" + filename
    cmd = (COMPOSE + ["exec", "-T", "-u", "git", "gitea", "curl", "--noproxy", "*", "-fsS",
                      "--connect-timeout", "3", "--max-time", "6", "--cacert", "/m606-tls/root.pem", url]
           if app == "gitea" else
           COMPOSE + ["exec", "-T", "-e", "SSL_CERT_FILE=/m606-tls/root.pem", "bao", "wget", "-Y", "off",
                      "-S", "-T", "5", "-O", "-", url])
    child, data = run(cmd, timeout=16)
    data.update({"app_context": app, "phase": phase, "expected_dns_name": SERVICE,
                 "received_bytes": len(child.stdout), "sha256_stdout": sha256(child.stdout).hexdigest()})
    save(f"{phase}-{app}-{filename.replace('.', '-')}-transport", data)
    if child.stdout:
        with (OUT / f"{phase}-{app}-{filename}").open("xb") as f:
            f.write(child.stdout)
    if allow_failure:
        assert child.returncode and not child.stdout
    elif child.returncode:
        raise RuntimeError(f"{phase} {app} {filename} exited {child.returncode}")
    return child.stdout


def verify(app, phase, epoch):
    name = f"epoch{epoch}"
    received, signature = (fetch(app, phase, name + ext) for ext in (".json", ".p7s"))
    assert received == (TRUST / f"manifest-{name}.json").read_bytes()
    assert signature == (TRUST / f"manifest-{name}.p7s").read_bytes()
    with TemporaryDirectory(prefix=f"m606-{app}-cold-", dir=LAB / "private") as workspace:
        cwd = Path(workspace)
        empty = not list(cwd.iterdir())
        argv = ["openssl", "cms", "-verify", "-binary", "-inform", "DER", "-purpose", "any",
                "-content", str(OUT / f"{phase}-{app}-{name}.json"),
                "-in", str(OUT / f"{phase}-{app}-{name}.p7s"),
                "-CAfile", str(TRUST / "root.pem"), "-no-CApath", "-no-CAstore", "-out", os.devnull]
        process, row = run(argv, cwd=cwd)
    data = json.loads(received)
    assert data["epoch"] == epoch
    save(f"{phase}-{app}-cold-cms", {
        **row, "app_fetch_context": app, "empty_initial_working_directory": empty,
        "explicit_initial_trust_root": "evidence/trust/root.pem",
        "manifest_epoch": epoch, "current_experiment_epoch": 2,
        "manifest_sha256": sha256(received).hexdigest(),
        "signature_verified": process.returncode == 0,
    })
    assert empty and process.returncode == 0


def inspect(label, container, expected_running):
    argv = ["docker", "inspect", container, "--format",
            "{{.Image}} {{.State.Running}} {{.HostConfig.Privileged}} {{.HostConfig.ReadonlyRootfs}} {{json .HostConfig.PortBindings}}"]
    result = shell_record(label, argv).split(maxsplit=4)
    assert result[:4] == [IMAGE, str(expected_running).lower(), "false", "true"]
    assert json.loads(result[4]) in ({}, None)


def app_identity():
    child, row = run(COMPOSE + ["ps", "-q", "bao", "gitea"])
    assert child.returncode == 0
    ids = sorted(child.stdout.decode().split())
    assert len(ids) == 2
    return ids


def compare_application_reads(label):
    shell_record(label + "-bao", COMPOSE + ["exec", "-T", "-e", "BAO_ADDR=https://127.0.0.1:8200",
                  "-e", "BAO_CACERT=/m606-tls/root.pem", "bao", "bao", "status", "-format=json"])
    version = shell_record(label + "-gitea",
                           COMPOSE + ["exec", "-T", "-u", "git", "gitea", "curl",
                                      "--noproxy", "*", "-fsS", "--max-time", "5",
                                      "--cacert", "/m606-tls/root.pem", "https://127.0.0.1:3000/api/v1/version"])
    assert json.loads(version)["version"] == "1.25.5"


if __name__ == "__main__":
    if any(path.name != "authority-tls.crt" for path in OUT.iterdir()):
        OUT = OUT / ("repeat-" + uuid4().hex[:12])
        OUT.mkdir(exist_ok=False)
    before = app_identity()
    container = ""
    try:
        shell_record("publisher-start", COMPOSE + ["up", "-d", "--no-deps", "--pull", "never", SERVICE])
        container = shell_record("publisher-identity", COMPOSE + ["ps", "-q", SERVICE])
        inspect("publisher-initial-state", container, True)
        time.sleep(0.6)
        for app in ("bao", "gitea"):
            verify(app, "online-current", 2)
            verify(app, "online-old-signed", 1)
        shell_record("publisher-stop", COMPOSE + ["stop", "-t", "3", SERVICE])
        inspect("publisher-stopped-state", container, False)
        for app in ("bao", "gitea"):
            fetch(app, "publisher-offline", "epoch2.json", allow_failure=True)
        compare_application_reads("publisher-offline-service-read")
        shell_record("publisher-resume", COMPOSE + ["start", SERVICE])
        inspect("publisher-recovered-state", container, True)
        time.sleep(0.6)
        for app in ("bao", "gitea"):
            verify(app, "recovered-current", 2)
        shell_record("publisher-logs", COMPOSE + ["logs", "--no-log-prefix", SERVICE])
        assert before == app_identity()
        save("RESULT", {
            "scope": "LAB_ONLY_TRUST_ANCHOR",
            "authority": "Separate stock HTTPS NGINX process on the same private Docker network and host.",
            "published_bytes_checked_against_original": True,
            "two_app_container_clients_authenticated_authority_tls": True,
            "explicit_initial_local_root_required": True,
            "fresh_cms_verified_current_while_online": ["bao", "gitea"],
            "fresh_cms_authenticates_old_signed_epoch_while_online": ["bao", "gitea"],
            "both_fresh_downloads_failed_while_publisher_stopped": True,
            "both_business_service_read_probes_passed_while_publisher_stopped": True,
            "fresh_current_verification_recovered": ["bao", "gitea"],
            "both_application_containers_retained": before,
            "native_business_startup_enforcement_proved": False,
            "rollback_rejected_by_cms_alone": False,
            "independent_administration_domains_proved": False,
        })
        print((OUT / "RESULT.json").relative_to(LAB))
    except Exception as error:
        save("FAILURE", {"type": type(error).__name__, "detail": str(error), "time_utc": now()})
        raise
    finally:
        if container:
            shell_record("publisher-final-stop", COMPOSE + ["stop", "-t", "3", SERVICE])
            inspect("publisher-final-state", container, False)
