"""Join output inventory and W witness validation on the same existing originals."""

from hashlib import sha256
import json
import os
from pathlib import Path
import stat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIXTURE = ROOT / "G2_V825_R56_CHAIN_ISSUER_ABI_REBIND_V1" / "outputs"
WITNESS = "LOCAL_CONTROL_FLOW_WITNESS.jsonl"
REFERENCE = 32 * 1024 * 1024


def sha(raw):
    return sha256(raw).hexdigest()


def reference(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def pinned(ref):
    raw = Path(ref["path"]).read_bytes()
    assert len(raw) == ref["bytes"] and sha(raw) == ref["sha256"], ref["path"]
    return raw


def committed(version):
    entry = json.loads((ROOT / f"G2_{version}_PARTIAL_LEDGER_V1.json").read_bytes())
    assert entry["state"] == "COMMITTED" and entry["revision"] == version
    return entry["acceptance"], json.loads(pinned(entry["acceptance"]))


def stamp(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_nlink, info.st_mode,
            getattr(info, "st_file_attributes", 0))


def witness_variants(raw):
    order = []
    offset = 0
    while offset < len(raw):
        end = raw.find(b"\n", offset)
        assert end >= offset, "R56_WITNESS_INCOMPLETE_LINE"
        item = json.loads(raw[offset:end])
        assert item["result"]["status"] == "PASS"
        order.append(item["variant_id"])
        offset = end + 1
    return order


def verify_archive(inventory, expected_witness, variants):
    files = inventory["files"]
    assert FIXTURE.is_dir() and not FIXTURE.is_symlink()
    assert len(files) == len({row["relative"].casefold() for row in files}) == 77
    expected_paths = {Path(row["relative"]) for row in files}
    observed_paths = {path.relative_to(FIXTURE) for path in FIXTURE.rglob("*") if path.is_file()}
    assert expected_paths == observed_paths, "R56_ARCHIVE_ROSTER"
    receipts = []
    witness_bytes = 0
    for row in files:
        relative = Path(row["relative"])
        assert not relative.is_absolute() and ".." not in relative.parts
        path = FIXTURE / relative
        assert path.resolve(strict=True) == path, "R56_ARCHIVE_ALIAS"
        size = row["bytes"]
        assert type(size) is int and 0 <= size <= 524288
        with path.open("rb", buffering=0) as original:
            before = os.fstat(original.fileno())
            assert stat.S_ISREG(before.st_mode) and before.st_nlink == row["link_count"] == 1
            assert not getattr(before, "st_file_attributes", 0) & 0x400
            assert before.st_dev == row["device"] and before.st_ino == int(row["file_index"]) and before.st_size == size
            raw = original.read(size + 1)
            assert len(raw) == size and sha(raw) == row["sha256"]
            if row["relative"] == WITNESS:
                assert str(path) == expected_witness["path"] and row["sha256"] == expected_witness["sha256"]
                assert size == expected_witness["bytes"] and witness_variants(raw) == variants
                witness_bytes = size + 1
            assert stamp(os.fstat(original.fileno())) == stamp(before)
        assert original.closed
        receipts.append({"relative": str(relative), "device": before.st_dev, "file_index": str(before.st_ino),
                         "bytes": size, "sha256": row["sha256"], "requested": size + 1, "EOF": True, "closed": True})
    assert witness_bytes == 128148
    return receipts, witness_bytes


def main():
    v848_ref, v848 = committed("V848")
    v887_ref, v887 = committed("V887")
    v888_ref, v888 = committed("V888")
    observed = v848["R56_joined_V825"]
    inventory = json.loads(pinned(observed["inputs"]["inventory"]))
    chain = json.loads(pinned(observed["inputs"]["raw_chain"]))
    assert chain["state"] == "PASS_ORDINARY_AUTHORIZED_FOUR_LEVEL_CHAIN_FULL_SAME_W"
    work = chain["roles"]["W"]["role_receipt"]["workload"]
    assert len(work["variants"]) == 20 and work["budget"]["faults"] == 37 and work["budget"]["callbacks"] == 66
    receipts, witness_bytes = verify_archive(inventory, work["witness"], work["variants"])
    new_archive = sum(row["requested"] for row in receipts)
    old_archive = observed["postrun_inventory"]["combined_reported_postrun_read_requests"]
    assert new_archive == observed["postrun_inventory"]["inventory_read_requests"] == 179822
    assert old_archive == 704111 and old_archive - new_archive == 524289
    assert observed["active_chain_witness_read_requested"] == witness_bytes
    comparative = v887["r56"]["scenarios"]["same_shape_if_full_106_object_outer_intake_also_required"]["selected_read_requests"]
    prior_body = 24262091
    holder = json.loads(pinned(v888["r56"]["actual"]))
    assert holder["state"] == "PASS_CURRENT_ROOT_PREINIT_CARRIER_AND_PREFIX_ONLY"
    holder_cost = holder["holder_terminal_meter"]["read_requests"] + holder["holder_terminal_meter"]["tail_read_requests"]
    updated = comparative - prior_body + holder_cost
    updated_with_old_archive, updated_with_new_archive = updated + old_archive, updated + new_archive
    assert (updated,updated_with_old_archive,updated_with_new_archive) == (33326412,34030523,33506234)
    receipt = {"schema":"g2-v889-r56-ordinary-single-read-inventory-and-conditional-r2/1","state":"PASS_SAME_ORIGINAL_V825_INVENTORY_WITH_SINGLE_WITNESS_READ",
               "basis":{"V848":v848_ref,"V887":v887_ref,"V888":v888_ref},"witness_variants":len(work["variants"]),
               "actual_files":receipts,"measured_archive_requested":new_archive,"witness_body_and_EOF_requested":witness_bytes,
               "previous_postrun_archival_requested":old_archive,"archival_duplicate_request_removed":old_archive-new_archive,
               "earlier_active_W_read_remains":observed["active_chain_witness_read_requested"],
               "conditional_named_R2":{"reference_32MiB":REFERENCE,"old_holder_body_replaced":prior_body,
                   "new_observed_holder_calls_read_requests":holder_cost,"updated_before_archival":updated,
                   "with_previous_archive":updated_with_old_archive,"with_one_read_archive":updated_with_new_archive,
                   "reference_remaining_before_other_costs":REFERENCE-updated_with_new_archive},
               "scope":"Actual postrun readback of existing ordinary V825 originals. Conditional join of different named fixture windows only; implicit loader, live authority, true ROOT/H/L/W workload and failure tails remain outside the subtotal.",
               "formal_native_starts":0,"formal_R56_starts":0,"new_role_starts":0,"protected_writes":0}
    with (HERE / "single_read_archive.actual.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(receipt,f,ensure_ascii=False,indent=2)
        f.write("\n")
    print(json.dumps({k:receipt[k] for k in ("state","measured_archive_requested","archival_duplicate_request_removed","conditional_named_R2")}))


if __name__ == "__main__":
    main()
