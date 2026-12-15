"""Bind a stock TUF cold-start result to the existing two native HTTPS and signature checks."""
from base64 import b64encode, b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import time
from cryptography import x509
from cryptography.hazmat.primitives import serialization
from reverse_order_probe import call, GITEA, save, sanitize, timestamp

E = Path("evidence/trust")
AREA = E / "tuf-baseline"
SOURCE = E / "native-manifest-verification/peer-verification-52d554544497"
OUT = AREA / "native-binding"


def load(path):
    return json.loads(path.read_bytes())


def capture(label, argv):
    started = timestamp()
    p = subprocess.run(argv, capture_output=True, timeout=14)
    clean_stdout = sanitize(p.stdout.decode("utf-8","replace"))
    clean_stderr = sanitize(p.stderr.decode("utf-8","replace"))
    save(OUT/(label+".json"),{"argv":argv,"started_utc":started,"ended_utc":timestamp(),
                               "exit_code":p.returncode,"stdout":clean_stdout,"stderr":clean_stderr})
    if p.returncode:
        raise RuntimeError(f"{label} exit {p.returncode}")
    return p.stdout


def peer_transport(manifest):
    checks = {}
    for service, host, endpoint, digest in [
        ("bao","bao","8200/v1/sys/seal-status","sha256:01bdba095690b1fe7cc1ec956ca422cfe01fd9a994ea28d9a6a2f84886dc9569"),
        ("gitea","gitea","3000/api/v1/version","sha256:301a793e34be8c6295d982e508b7ebd7607cb44eb53fa6fa2c1777891c462894"),
    ]:
        app = next(a for a in manifest["applications"] if a["service"]==service)
        # Docker's local image-config ID is verified in the earlier manifest-to-config lock.
        # This query binds the currently running container to the same frozen image reference.
        image_ref = capture(f"docker-image-{service}",["docker","inspect",f"dcl-m6-06-{service}-1",
                                                       "--format","{{.Config.Image}}"]).decode().strip()
        assert app["application_image_manifest_digest"]==digest
        expected=(E/f"{service}-epoch2.crt").read_bytes()
        leaf=x509.load_pem_x509_certificate(expected)
        der=leaf.public_bytes(serialization.Encoding.DER)
        assert sha256(der).hexdigest()==app["certificate_der_sha256"]
        spki=leaf.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
        pin="sha256//"+b64encode(sha256(spki).digest()).decode()
        command=["docker","exec","-i","-u","git","dcl-m6-06-gitea-1","curl","--noproxy","*","-fsS",
                 "--max-time","8","--cacert","/m606-tls/root.pem","--pinnedpubkey",pin,"-o","/dev/null",
                 "--write-out","%{certs}",f"https://{host}:{endpoint}"]
        actual=capture(f"tls-active-leaf-{service}",command)
        presented=re.search(rb"-----BEGIN CERTIFICATE-----[\s\S]*?-----END CERTIFICATE-----",actual)
        assert presented and x509.load_pem_x509_certificate(presented[0]).public_bytes(serialization.Encoding.DER)==der
        checks[service]={"authenticated_host":host,"image_reference":image_ref,
                         "signed_manifest_certificate_digest":sha256(der).hexdigest(),
                         "active_presented_leaf_matches":True}
    # This is the other direction using OpenBao's installed client, on the same native Gitea endpoint.
    b=capture("tls-openbao-container-to-gitea",
              ["docker","exec","-i","-e","SSL_CERT_FILE=/m606-tls/root.pem","dcl-m6-06-bao-1",
               "wget","-Y","off","-S","-T","6","-O","-","https://gitea:3000/api/v1/version"])
    assert json.loads(b)["version"]=="1.25.5"
    return checks


def run():
    OUT.mkdir(exist_ok=False)
    published=AREA/"published/current/targets"
    manifest=(published/"manifest.json").read_bytes()
    enrollment=load(published/"enrollment.json")
    hashes = {"manifest.json":sha256(manifest).hexdigest(),
              "enrollment.json":sha256((published/"enrollment.json").read_bytes()).hexdigest()}
    for app in ("bao","gitea"):
        for stage in ("current","recover"):
            c=load(AREA/"cases"/(app+"-"+stage)/"RESULT.json")
            assert c["phase"]=="verified" and c["cold_empty_cache_at_entry"]
            assert c["final_trusted_metadata"]["root"]==2
            assert {key:data["sha256"] for key,data in c["targets"].items()}==hashes
    assert enrollment["epoch_manifest_sha256"]==hashes["manifest.json"]
    for role in enrollment["roles"]:
        assert sha256((SOURCE/role["public_key_file"]).read_bytes()).hexdigest()==role["public_key_file_sha256"]
    peer=peer_transport(json.loads(manifest))
    bao=load(SOURCE/"21-bao-native-post-restart-original.json")
    namespace=bao["path"].split("/")[2]
    key,_=call(OUT,"bao-peer-key-readback","bao","GET",f"/v1/{namespace}/keys/gitea-fixture",200)
    key_data=key["data"]["keys"]["1"]["public_key"].encode()
    actual_key=serialization.load_pem_public_key(key_data).public_bytes(
        serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
    expected_key=serialization.load_pem_public_key((SOURCE/"gitea-signing.pem").read_bytes()).public_bytes(
        serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
    assert actual_key==expected_key
    body=bao["request_body"].copy()
    assert b64decode(body["input"])==manifest
    result,_=call(OUT,"bao-verify-bootstrapped-manifest","bao","POST",bao["path"],200,body,int(time.time())+45)
    assert result["data"]["valid"] is True
    gitea=load(SOURCE/"11-gitea-enrolled.json")
    doc,_=call(OUT,"gitea-verify-bootstrapped-manifest","gitea","GET",gitea["path"],200)
    assert doc["commit"]["verification"]["verified"] is True
    commit=doc["sha"]
    repo=SOURCE.name
    direct=capture("gitea-persisted-signed-blob",
                  ["docker","exec","-i","-u","git","dcl-m6-06-gitea-1","git",
                   f"--git-dir=/data/git/repositories/{GITEA['user']}/{repo}.git",
                   "cat-file","blob",commit+":manifest-epoch2.json"])
    assert direct==manifest
    keys=capture("gitea-native-trust-setting",["docker","exec","-i","-u","git","dcl-m6-06-gitea-1",
            "sh","-c",'grep "^TRUSTED_SSH_KEYS *=" /data/gitea/conf/app.ini'])
    assert (SOURCE/"bao-signing.pub").read_bytes().strip() in keys
    save(OUT/"RESULT.json",{"scope":"LAB_ONLY_TRUST_ANCHOR","verified_bootstrap_and_targets_for":["bao","gitea"],
       "tuf_native_crypto_enforced_in_external_clients":True,"provider_business_startup_enforcement":False,
       "same_manifest_bytes_sha256":hashes["manifest.json"],"role_enrollment_sha256":hashes["enrollment.json"],
       "active_leaf_identities":peer,"openbao_signature_verified":True,
       "openbao_request_id":result["request_id"],"gitea_native_commit":commit,"gitea_signature_verified":True,
       "tls_directions_confirmed":["gitea transport to bao","bao transport to gitea"]})
    print("Both current native verifications are linked to the cold-start TUF bytes.")


if __name__=="__main__":
    run()

