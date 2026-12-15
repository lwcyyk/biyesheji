"""Build signed TUF test metadata for the already frozen M6-06 manifest bytes."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

LAB = Path(__file__).resolve().parent
TRUST = LAB / "evidence/trust"
AREA = TRUST / "tuf-baseline"
sys.path.insert(0, str(LAB / "private/tuf-baseline-material/packages"))

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.serialization import pkcs7
from securesystemslib.signer import CryptoSigner
from tuf.api.metadata import MetaFile, Metadata, Root, Snapshot, TargetFile, Targets, Timestamp


def new_file(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)


def signed(metadata, signer):
    result = Metadata(metadata)
    result.sign(signer)
    return result.to_bytes()


def build():
    now = datetime.now(timezone.utc)
    expiry = now + timedelta(days=1)
    area = AREA / "published"
    area.mkdir(exist_ok=False)
    current_role = {name: CryptoSigner.generate_ed25519() for name in ("timestamp", "snapshot", "targets")}
    root1, root2, wrong = [CryptoSigner.generate_ed25519() for _ in range(3)]
    def root_payload(version, signer):
        root = Root(version=version, expires=expiry, consistent_snapshot=False)
        root.add_key(signer.public_key, "root")
        for name, role in current_role.items():
            root.add_key(role.public_key, name)
        return root
    roots = {1: signed(root_payload(1, root1), root1)}
    rotated = Metadata(root_payload(2, root2))
    rotated.sign(root1)
    rotated.sign(root2, append=True)
    roots[2] = rotated.to_bytes()
    assert root1.public_key.keyid != root2.public_key.keyid
    new_file(AREA / "bootstrap/1.root.json", roots[1])
    ca = x509.load_pem_x509_certificate((TRUST / "root.pem").read_bytes())
    pki = LAB / "private/pki"
    ca_key = serialization.load_pem_private_key((pki / "offline-root.key").read_bytes(),
                                               (pki / "offline-passphrase.txt").read_bytes())
    cms = pkcs7.PKCS7SignatureBuilder().set_data(roots[1]).add_signer(ca, ca_key, hashes.SHA256()).sign(
        serialization.Encoding.DER, [pkcs7.PKCS7Options.DetachedSignature, pkcs7.PKCS7Options.Binary])
    new_file(AREA / "bootstrap/1.root.p7s", cms)
    enrollment = (TRUST / "native-manifest-verification/peer-verification-52d554544497/enrollment.json").read_bytes()
    verified_targets = {}
    for version, profile in [(1, "prior"), (2, "current")]:
        repository = area / profile
        metadata = repository / "metadata"
        new_file(metadata / "1.root.json", roots[1])
        if version == 2:
            new_file(metadata / "2.root.json", roots[2])
        manifest = (TRUST / f"manifest-epoch{version}.json").read_bytes()
        payloads = {"manifest.json": manifest}
        if version == 2:
            payloads["enrollment.json"] = enrollment
        for name, data in payloads.items():
            new_file(repository / "targets" / name, data)
        targets = signed(Targets(version=version, expires=expiry, targets={
            name: TargetFile.from_data(name, data, ["sha256"]) for name, data in payloads.items()
        }), current_role["targets"])
        snapshot = signed(Snapshot(version=version, expires=expiry, meta={
            "targets.json": MetaFile.from_data(version, targets, ["sha256"])
        }), current_role["snapshot"])
        snapshot_meta = MetaFile.from_data(version, snapshot, ["sha256"])
        timestamp = signed(Timestamp(version=version, expires=expiry, snapshot_meta=snapshot_meta),
                           current_role["timestamp"])
        new_file(metadata / "targets.json", targets)
        new_file(metadata / "snapshot.json", snapshot)
        new_file(metadata / "timestamp.json", timestamp)
        verified_targets[profile] = {name: sha256(data).hexdigest() for name, data in payloads.items()}
        if version == 2:
            corrupt = manifest.replace(b'"epoch": 2', b'"epoch": 1', 1)
            assert len(corrupt) == len(manifest) and corrupt != manifest
            new_file(area / "variants/corrupt-target.json", corrupt)
            new_file(area / "variants/wrong-signer-timestamp.json", signed(
                Timestamp(version=2, expires=expiry, snapshot_meta=snapshot_meta), wrong
            ))
            new_file(area / "variants/expired-timestamp.json", signed(
                Timestamp(version=2, expires=now-timedelta(minutes=2), snapshot_meta=snapshot_meta),
                current_role["timestamp"]
            ))
    manifest = {
        "scope": "LAB_ONLY_TRUST_ANCHOR; stock Python TUF baseline",
        "material_created_at": now.isoformat(), "valid_metadata_expires_at": expiry.isoformat(),
        "bootstrap_root_sha256": sha256(roots[1]).hexdigest(),
        "root_role_key_versions": {"1": root1.public_key.keyid, "2": root2.public_key.keyid},
        "root2_signatures": sorted(rotated.signatures), "verified_targets": verified_targets,
        "root_role_keys_never_written_to_disk": True,
    }
    new_file(AREA / "METADATA_FIXTURE.json", (json.dumps(manifest, indent=2)+"\n").encode())
    print("Created signed epoch-1/2 TUF repositories, three negative fixtures and detached CMS bootstrap signature.")


if __name__ == "__main__":
    build()

