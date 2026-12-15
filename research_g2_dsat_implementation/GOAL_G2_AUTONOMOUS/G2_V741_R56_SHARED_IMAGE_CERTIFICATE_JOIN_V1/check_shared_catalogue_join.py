"""Join frozen V739 rows and V740 observations using controlled session models."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def pinned(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest
    return json.loads(raw)


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


def refused(call, issue):
    try:
        call()
    except ValueError as error:
        assert str(error) == issue, (str(error), issue)
    else:
        raise AssertionError("A negative authority or backing control was accepted")


consumer = runpy.run_path(str(HERE / "shared_runtime_catalogue.py"))["SharedRuntimeCatalogue"]
stage = runpy.run_path(str(HERE / "stage_role_wiring.py"))
catalogues = pinned(ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1/census_read_floor.actual.json",
                    "c3a90f3fbafc33efda6f01000ae02f43d0033aedacfedb12eeda31e21ee785bf")
observed = pinned(ROOT / "G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1/shared_image_custody.actual.json",
                  "2b424c47b4b533ac543c0f9a635bd4ee0f08209207ef150d3c5f5f33d5a7f659")
offered = [{k: row[k] for k in ("path", "bytes", "sha256", "identity")} for row in observed["holders"]]
offered_paths = {row["path"].casefold() for row in offered}
base_cert = {"path": r"D:\G2-CC02-FormalHostCode-V1\INERT_V741_TEST_CERTIFICATE.json", "bytes": 512, "sha256": "b" * 64}
attempt = "a" * 64


def rows_for(role):
    label = role if role in ("ROOT", "H") else "inner_L_W"
    result = catalogues["catalogues_under_observed_prefix_assumption"][label]
    return [{k: catalogues["sources"][name][k] for k in ("path", "bytes", "sha256", "identity")}
            for name in result["keys"]]


def fixture(role, *, inputs=None, change_proof=None, change_live=None, wrong_digest=False):
    same_role = next(row for row in observed["roles"] if row["role"] == role)
    proof = deepcopy(same_role["mapping_receipt"])
    data = {"schema": "r56-shared-runtime-images/1", "role": role, "attempt": attempt,
            "certificate": base_cert.copy(), "holder": {"pid": 66000, "created": "134411179001000000"},
            "recipient": {k: same_role["birth"][k] for k in ("pid", "created")}, "files": deepcopy(offered)}
    if inputs is not None:
        inputs(data)
    now = {k: data[k].copy() for k in ("holder", "recipient")}
    reads, checks, map_checks = [], [], []

    def originals():
        checks.append(len(checks) + 1)
        seen = deepcopy(now)
        if change_live:
            change_live(seen, len(checks))
        return seen

    def images():
        map_checks.append(True)
        if change_proof:
            change_proof(proof)
        return proof

    message = canonical(data)
    digest = "0" * 64 if wrong_digest else sha256(message).hexdigest()
    obj = consumer(role=role, expected_attempt=attempt, offer_bytes=message, approved_offer_sha256=digest,
                   observe_originals=originals, verify_live_images=images)
    return obj, reads, checks, map_checks


if __name__ == "__main__":
    positives = {}
    for role in ("ROOT", "H", "L", "W"):
        obj, reads, checks, maps = fixture(role)
        rows = rows_for(role)
        assert len({r["path"].casefold() for r in rows}) == len(rows)
        obj.read_catalogue(role, base_cert, rows, reads.append)
        assert obj.state == "SHARED_RUNTIME_CATALOGUE_ADMITTED" and len(maps) == 1 and len(checks) == 3
        assert [r for r in rows if r["path"].casefold() not in offered_paths] == reads
        refused(lambda: obj.read_catalogue(role, base_cert, rows, reads.append), "SHARED_CATALOGUE_ALREADY_SPENT")
        obj.before_success_receipt()
        assert obj.state == "ROLE_SUCCESS_CUSTODY_CHECKED" and len(checks) == 4
        positives[role] = {"selected_shared": len(rows) - len(reads), "remaining_full_reads": len(reads),
                           "remaining_body_bytes": sum(row["bytes"] for row in reads), "live_checks": len(checks)}
    assert sum(row["selected_shared"] for row in positives.values()) == 68

    negatives = {}
    def gate(name, issue, *, make=None, mutate_rows=None, cert=None):
        obj, reads, _, _ = fixture("W", **(make or {}))
        rows = rows_for("W")
        if mutate_rows is not None:
            mutate_rows(rows)
        refused(lambda: obj.read_catalogue("W", cert or base_cert, rows, reads.append), issue)
        assert not reads and obj.state == "UNKNOWN_NO_RETRY"
        negatives[name] = issue

    refused(lambda: fixture("W", wrong_digest=True), "SHARED_CATALOGUE_APPROVED_OFFER")
    negatives["unapproved_offer"] = "SHARED_CATALOGUE_APPROVED_OFFER"
    refused(lambda: fixture("W", inputs=lambda x: x.update(role="H")), "SHARED_CATALOGUE_OFFER_SCOPE")
    negatives["replay_role"] = "SHARED_CATALOGUE_OFFER_SCOPE"
    refused(lambda: fixture("W", inputs=lambda x: x.update(attempt="b" * 64)), "SHARED_CATALOGUE_OFFER_SCOPE")
    negatives["replay_attempt"] = "SHARED_CATALOGUE_OFFER_SCOPE"
    gate("different_certificate", "SHARED_CATALOGUE_WRONG_CERTIFICATE", cert={**base_cert, "sha256": "e" * 64})
    gate("stale_holder_birth", "SHARED_CATALOGUE_ORIGINAL_INSTANCE_CHANGED",
         make={"change_live": lambda x, n: x["holder"].update(created="134411179001000001")})
    gate("stale_recipient_birth", "SHARED_CATALOGUE_ORIGINAL_INSTANCE_CHANGED",
         make={"change_live": lambda x, n: x["recipient"].update(created="134411179001000001")})
    gate("missing_approved_image", "SHARED_CATALOGUE_MISSING_APPROVED_IMAGE",
         mutate_rows=lambda rows: rows.remove(next(r for r in rows if r["path"].casefold() in offered_paths)))
    gate("wrong_certificate_file_digest", "SHARED_CATALOGUE_ROW_BINDING",
         mutate_rows=lambda rows: next(r for r in rows if r["path"].casefold() in offered_paths).update(sha256="f" * 64))
    gate("case_alias_row", "SHARED_CATALOGUE_ROW_ALIAS",
         mutate_rows=lambda rows: rows.append({**rows[0], "path": rows[0]["path"].upper()}))
    gate("same_bytes_wrong_mapping", "SHARED_CATALOGUE_BACKING_REFUSAL",
         make={"change_proof": lambda receipt: receipt["matched"][0].update(status=3221225684)})
    gate("wrong_file_id", "SHARED_CATALOGUE_LIVE_IMAGE_BINDING",
         make={"change_proof": lambda receipt: receipt["matched"][0].update(identity="f" * 48)})
    gate("partial_image_proof", "SHARED_CATALOGUE_LIVE_IMAGE_PROOF",
         make={"change_proof": lambda receipt: receipt["matched"].pop()})

    obj, reads, _, _ = fixture("W", change_live=lambda x, n: x.clear() if n == 4 else None)
    obj.read_catalogue("W", base_cert, rows_for("W"), reads.append)
    refused(obj.before_success_receipt, "SHARED_CATALOGUE_ORIGINAL_INSTANCE_CHANGED")
    assert obj.state == "UNKNOWN_NO_RETRY"
    negatives["terminal_holder_lost"] = "SHARED_CATALOGUE_ORIGINAL_INSTANCE_CHANGED"

    staged = {}
    for name in stage["DIGESTS"]:
        original, patched = stage["source_pair"](name)
        assert original != patched and patched.count("shared.read_catalogue(") == 1
        assert patched.count("shared.before_success_receipt()") == (2 if name == "targeted_validator.py" else 1)
        if name != "root_provider.py":
            assert patched.count("module_origins(" if name == "trusted_h.py" else "verify_loaded_origins(") >= original.count(
                "module_origins(" if name == "trusted_h.py" else "verify_loaded_origins(")
        staged[name] = {"ancestor_sha256": stage["DIGESTS"][name], "candidate_bytes": len(patched.encode("utf-8")),
                        "candidate_sha256": sha256(patched.encode("utf-8")).hexdigest()}
    print(json.dumps({"state": "PASS_R56_SHARED_CATALOGUE_JOIN_MODELS_ONLY", "positives": positives,
                      "negatives": negatives, "staged_sources": staged, "formal_R56_starts": 0}, indent=2))
