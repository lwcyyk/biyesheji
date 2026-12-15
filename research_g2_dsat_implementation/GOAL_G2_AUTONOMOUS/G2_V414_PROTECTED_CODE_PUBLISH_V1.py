"""Copy the three frozen V414 images with the previously used Win32 publisher."""

import hashlib
import json
import os
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "G2_NATIVE_INPUT_V414_REBOUND_DRAFT_V1"
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
PLAN = PACKAGE / "protected_publication.plan.json"
PLAN_SHA = "0cec65987523e432720d808412353c67a3bc6abcee47071db1c745fbbcded815"
PARENT = "ea66413a66410931fc8a1b00000002000000000000000000"
SDK = CODE / "cc02_windows_host_1a8397bec67994ad.py"
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
RECEIPT_CAP = 65536
IMAGE_BYTES = 754176
START_SLOT = PACKAGE / "publication.slot.jsonl"
ACTUAL = PACKAGE / "publication.actual.json"


def need(value, message):
    if not value:
        raise RuntimeError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def bounded(path, digest, maximum):
    with path.open("rb", buffering=0) as source:
        data = source.read(maximum + 1)
    need(len(data) <= maximum and sha(data) == digest, f"FROZEN_SOURCE:{path.name}")
    return data


def wire(obj):
    return (json.dumps(obj, ensure_ascii=True, separators=(",", ":")) + "\n").encode()


def append(file, item):
    raw = wire(item)
    need(file.tell() + len(raw) <= RECEIPT_CAP, "JOURNAL_CAP")
    need(file.write(raw) == len(raw), "JOURNAL_SHORT_WRITE")
    os.fsync(file.fileno())


def load():
    plan = json.loads(bounded(PLAN, PLAN_SHA, 8192))
    wanted = {"S": "g2_native_supervisor_v36.exe", "Root": "g2_native_outer_entry_v31.exe",
              "Entry": "g2_native_entry_authority_v4.exe"}
    rows = plan["targets"]
    need(len(rows) == 3 and {row["role"] for row in rows} == set(wanted), "EXACT_ROLES")
    need(sum(row["bytes"] for row in rows) == IMAGE_BYTES and plan["root_file_id"] == PARENT, "EXACT_SCOPE")
    for row in rows:
        need(Path(row["target"]) == CODE / wanted[row["role"]], "EXACT_TARGET")
        need(ROOT in Path(row["source"]).parents, "EXACT_SOURCE_ROOT")
    b = bounded(SDK, SDK_SHA, 262144)
    module = types.ModuleType("_v414_exact_protected_code_sdk")
    module.__file__ = str(SDK)
    sys.modules[module.__name__] = module
    exec(compile(b, str(SDK), "exec"), module.__dict__)
    limits = module.default_limits()
    limits["R2"].update(work_calls=512, tail_calls=128, work_read_bytes=2097152, tail_read_bytes=131072)
    limits["R3"].update(handles=16, named_bytes=2097152)
    limits["R4"]["files"] = 3
    limits["R6"]["write_bytes"] = IMAGE_BYTES
    limits["R7"]["retained_bytes"] = IMAGE_BYTES
    return rows, module, module.Win32(module.new_budget(limits))


def main(mode):
    rows, sdk, api = load()
    need(not api.exists(START_SLOT) and not api.exists(ACTUAL)
         and all(not api.exists(Path(row["target"])) for row in rows), "CREATE_NEW_ONLY")
    with api.open(CODE, 0x120081, directory=True, share=3) as parent:
        parent_facts = api.identity(parent, CODE, directory=True)
        pd = api.descriptor(parent)
        need(parent_facts["identity"] == PARENT and pd["owner"] == "S-1-5-32-544"
             and pd["protected"], "CODE_PARENT_PROTECTION")
        if mode == "--check":
            for row in rows:
                _, raw = api.file_bytes(Path(row["source"]), row["bytes"])
                need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "INPUT_PIN")
            result = {"state": "PASS_READ_ONLY_THREE_FROZEN_INPUTS", "parent": parent_facts["identity"],
                      "source_bytes": IMAGE_BYTES, "protected_writes": 0, "formal_native_starts": 0}
            print(json.dumps(result))
            return 0
    # Reject an ordinary publisher before the first marker or target creation.
    publisher = sdk.verified_admin(api, job_free=False)
    if mode != "--publish":
        raise RuntimeError("MODE_REQUIRED")
    result = {"state": "UNKNOWN_NO_RETRY", "publisher": publisher, "objects": [],
              "protected_target_tries": 0, "old_files_or_acls_changed": 0, "formal_native_starts": 0,
              "formal_proofs_or_authorization_changed": 0}
    with api.open(CODE, 0x120081, directory=True, share=3) as parent:
        now = api.identity(parent, CODE, directory=True)
        need(now == parent_facts, "ORIGINAL_PARENT_REOPEN")
        pd = api.descriptor(parent)
        with api.linked_ordinary_token() as ordinary:
            need(not api.allowed_mask(pd["raw"], ordinary) & 0xD0156, "ORDINARY_PARENT_MUTATION")
        bodies = []
        for row in rows:
            origin, raw = api.file_bytes(Path(row["source"]), row["bytes"])
            need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "INPUT_PIN")
            bodies.append((origin, raw))
        need(sum(len(raw) for _, raw in bodies) == IMAGE_BYTES, "PUBLICATION_SIZE")
        sd = "O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FRFX;;;" + sdk.OWNER_SID + ")"
        with START_SLOT.open("xb", buffering=0) as journal:
            append(journal, {"state": "CREATE_NEW_SCOPE", "plan_sha256": PLAN_SHA,
                             "publisher": publisher, "parent": parent_facts["identity"]})
            try:
                for row, (origin, body) in zip(rows, bodies):
                    target = Path(row["target"])
                    append(journal, {"state": "CREATE_NEW_ISSUED", "role": row["role"], "path": str(target)})
                    result["protected_target_tries"] += 1
                    with api.open(target, 0xC0020080, create=True, sddl=sd, share=1) as file:
                        first = api.identity(file, target)
                        need(first["bytes"] == 0, "CREATED_LEAF_NOT_EMPTY")
                        append(journal, {"state": "NEW_IDENTITY", "role": row["role"], "id": first["identity"]})
                        for offset in range(0, len(body), 8192):
                            api.write(file, body[offset:offset + 8192])
                        api.flush(file)
                    facts, observed = api.file_bytes(target, len(body), expected_id=first["identity"])
                    need(observed == body and sha(observed) == row["sha256"], "ORIGINAL_BYTES")
                    del observed
                    with api.open(target, 0x120089, share=1) as file:
                        final = api.identity(file, target)
                        descriptor = api.descriptor(file)
                        with api.linked_ordinary_token() as ordinary:
                            mask = api.allowed_mask(descriptor["raw"], ordinary)
                        need(final == facts and descriptor["owner"] == "S-1-5-32-544"
                             and descriptor["protected"] and (mask & 0x21) == 0x21 and not mask & 0xD0156,
                             "ORIGINAL_AND_ORDINARY_RX")
                    record = {"role": row["role"], "path": str(target), "bytes": len(body),
                              "sha256": row["sha256"], "input_identity": origin["identity"],
                              "identity": final["identity"], "owner": descriptor["owner"],
                              "descriptor_sha256": descriptor["sha256"], "ordinary_maximum": mask,
                              "file_flushed_and_read_back": True}
                    result["objects"].append(record)
                    append(journal, {"state": "OBJECT_VERIFIED", **record})
            except Exception as error:
                result["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
            else:
                if api.identity(parent, CODE, directory=True) == parent_facts:
                    result["state"] = "PASS_THREE_PHYSICAL_CODE_COPIES"
                else:
                    result["issue"] = {"type": "RuntimeError", "message": "PARENT_FINAL_UNKNOWN"}
            append(journal, {"state": result["state"], "tries": result["protected_target_tries"]})
    result["known_handles_final"] = api.budget.live_handles
    result["usage"] = api.budget.snapshot()
    if result["known_handles_final"] != 0:
        result["state"] = "UNKNOWN_NO_RETRY"
    raw = wire(result)
    need(len(raw) <= RECEIPT_CAP, "PUBLICATION_RECEIPT_CAP")
    with ACTUAL.open("xb", buffering=0) as record:
        need(record.write(raw) == len(raw), "PUBLICATION_RECEIPT_SHORT_WRITE")
        os.fsync(record.fileno())
    print(json.dumps({"state": result["state"], "known_handles_final": result["known_handles_final"],
                      "objects": len(result["objects"]), "formal_native_starts": 0}))
    return 0 if result["state"] == "PASS_THREE_PHYSICAL_CODE_COPIES" else 2


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in ("--check", "--publish"), "PUBLICATION_ARGUMENTS")
    sys.exit(main(sys.argv[1]))
