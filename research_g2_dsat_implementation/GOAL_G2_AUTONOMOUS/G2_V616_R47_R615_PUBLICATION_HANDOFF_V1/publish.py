"""Publish the tested R615 supervisor once into the existing protected tree."""
from contextlib import ExitStack
import ctypes
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SOURCE = BASE / "G2_V615_R47_JOINED_READ_BUDGET_AND_T20_V1/run_dsat_poison28_supervisor_r615.py"
TARGET_DIR = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code")
TARGET = TARGET_DIR / "run_dsat_poison28_supervisor_r615.py"
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
OUTPUT = HERE / "publication.actual.json"
JOURNAL = HERE / "publication.journal.jsonl"
SOURCE_BYTES = 96628
SOURCE_SHA = "dff93268ea9d75a4f0b28071a87f1a54fb596440b2fbe40cb2b7bc4e6308fce5"
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
PARENT_ID = "ea66413a66410931750e1c00000001000000000000000000"
PARENT_SD = "67d67c7cce77c477803681940ad316bf48bb59c607e6940cb60a8f25df680f36"
FILE_SD = "226a6add4c98313094c94a82945235a9c4a03bf7ba46659b746d5d199ef812b2"
ORDINARY_MASK = 1179817


def load_sdk():
    with SDK.open("rb", buffering=0) as stream:
        raw = stream.read(187149)
    if len(raw) != 187148 or hashlib.sha256(raw).hexdigest() != SDK_SHA:
        raise ValueError("R615_PUBLICATION_SDK_CHANGED")
    module = types.ModuleType("_r615_publication_sdk")
    module.__file__ = str(SDK)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(SDK), "exec"), module.__dict__)
    return module


def write_journal(stream, api, message, *, tail=False):
    data = (json.dumps(message, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
    api.budget.charge("publication_journal_write_fsync", calls=2, write=len(data), tail=tail)
    if stream.write(data) != len(data):
        raise OSError("R615_JOURNAL_SHORT")
    os.fsync(stream.fileno())


def authority(api, handle, path, ordinary, *, directory):
    facts = api.identity(handle, path, directory=directory)
    descriptor = api.descriptor(handle)
    granted = api.allowed_mask(descriptor["raw"], ordinary)
    expected = PARENT_SD if directory else FILE_SD
    if (descriptor["owner"] != "S-1-5-32-544" or not descriptor["protected"] or
            descriptor["sha256"] != expected or granted != ORDINARY_MASK):
        raise ValueError("R615_PUBLICATION_AUTHORITY")
    return {**facts, "path": str(path), "owner": descriptor["owner"],
            "descriptor_sha256": descriptor["sha256"], "ordinary_maximum": granted}


def main():
    sdk = load_sdk()
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=512, tail_calls=128, work_read_bytes=1048576, tail_read_bytes=131072)
    limits["R3"]["handles"] = 16
    limits["R4"].update(files=1, directories=0)
    limits["R6"]["write_bytes"] = 262144
    limits["R7"]["retained_bytes"] = 262144
    api = sdk.Win32(sdk.new_budget(limits))
    # Verify the live elevated token before creating the journal or target.
    actor = sdk.verified_admin(api, job_free=True)
    if JOURNAL.exists() or OUTPUT.exists():
        raise ValueError("R615_PUBLICATION_ALREADY_ATTEMPTED")
    result = {"schema": "r47-r615-protected-publication/1", "state": "UNKNOWN_NO_RETRY",
              "preparer": actor, "source_path": str(SOURCE), "target_path": str(TARGET),
              "source_bytes": SOURCE_BYTES, "source_sha256": SOURCE_SHA, "target_create_attempted": 0,
              "target_create_issued": None,
              "formal_starts": 0, "automatic_retries": 0, "issue": None}
    journal = None
    try:
        with ExitStack() as held:
            ordinary = held.enter_context(api.linked_ordinary_token())
            parent = held.enter_context(api.open(TARGET_DIR, 0x120081, directory=True, share=3))
            before_parent = authority(api, parent, TARGET_DIR, ordinary, directory=True)
            sdk.need(before_parent["identity"] == PARENT_ID, "R615_PARENT_ID")
            sdk.need(not api.exists(TARGET), "R615_TARGET_EXISTS")
            source, original = sdk.hash_and_pin(api, SOURCE, SOURCE_SHA)
            held.enter_context(source)
            sdk.need(original["bytes"] == SOURCE_BYTES, "R615_SOURCE_LENGTH")
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            rewind = kernel.SetFilePointerEx
            rewind.argtypes = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_void_p, ctypes.c_uint32]
            rewind.restype = ctypes.c_int32
            api.budget.charge("SetFilePointerEx_source_rewind")
            api.win(rewind(source.value, 0, None, 0), "rewind original source")
            api.budget.charge("publication_journal_create")
            journal = JOURNAL.open("xb", buffering=0)
            api.budget.hold()
            write_journal(journal, api, {"stage": "SOURCE_PINNED", "source": original,
                                         "parent": before_parent, "target": str(TARGET)})
            write_journal(journal, api, {"stage": "CREATE_NEW_INTENT", "target": str(TARGET)})
            file_sd = ("O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FRFX;;;" +
                       sdk.OWNER_SID + ")")
            result["target_create_attempted"] = 1
            with api.open(TARGET, 0xc0020080, create=True, sddl=file_sd, share=1) as output:
                result["target_create_issued"] = 1
                initial = api.identity(output, TARGET)
                sdk.need(initial["bytes"] == 0, "R615_NEW_TARGET_NOT_EMPTY")
                digest, remaining = hashlib.sha256(), SOURCE_BYTES
                while remaining:
                    block = api.read(source, min(65536, remaining))
                    sdk.need(bool(block) and len(block) <= remaining, "R615_SOURCE_SHORT")
                    digest.update(block)
                    for offset in range(0, len(block), 8192):
                        api.write(output, block[offset:offset + 8192])
                    remaining -= len(block)
                sdk.need(not api.read(source, 1) and digest.hexdigest() == SOURCE_SHA, "R615_SOURCE_CHANGED")
                api.source_end_identity(source, original)
                api.flush(output)
                api.budget.charge("SetFilePointerEx_target_original_rewind")
                api.win(rewind(output.value, 0, None, 0), "rewind original target")
                facts = authority(api, output, TARGET, ordinary, directory=False)
                sdk.need(facts["identity"] == initial["identity"] and facts["bytes"] == SOURCE_BYTES,
                         "R615_TARGET_IDENTITY")
                digest, remaining = hashlib.sha256(), SOURCE_BYTES
                while remaining:
                    block = api.read(output, min(65536, remaining))
                    sdk.need(bool(block) and len(block) <= remaining, "R615_TARGET_SHORT")
                    digest.update(block)
                    remaining -= len(block)
                sdk.need(not api.read(output, 1) and digest.hexdigest() == SOURCE_SHA, "R615_TARGET_DIGEST")
                api.source_end_identity(output, facts)
            after_parent = authority(api, parent, TARGET_DIR, ordinary, directory=True)
            sdk.need(before_parent["identity"] == after_parent["identity"] and
                     before_parent["descriptor_sha256"] == after_parent["descriptor_sha256"],
                     "R615_PARENT_CHANGED")
            api.source_end_identity(source, original)
            result.update(state="PASS_PROTECTED_R615_PUBLICATION", source=original, target=facts,
                          target_sha256=SOURCE_SHA, target_EOF=True, same_target_identity=True, same_target_original_handle=True,
                          parent_before=before_parent, parent_after=after_parent)
            write_journal(journal, api, {"stage": "TARGET_VERIFIED", "target": facts,
                                         "sha256": SOURCE_SHA, "EOF": True})
    except Exception as error:
        result["state"] = "UNKNOWN_NO_RETRY"
        result["issue"] = {"type": type(error).__name__, "message": str(error)[:512],
                           "traceback": traceback.format_exc()[-4096:]}
        if journal is not None:
            try:
                write_journal(journal, api, {"stage": "UNKNOWN", "type": type(error).__name__}, tail=True)
            except Exception as journal_error:
                result["journal_issue"] = type(journal_error).__name__
    finally:
        if journal is not None:
            try:
                api.budget.charge("publication_journal_close", tail=True)
                journal.close()
                api.budget.released()
            except Exception as error:
                result["journal_close_issue"] = type(error).__name__
        result["named_budget_before_receipt"] = api.budget.snapshot()
        if api.budget.live_handles or api.budget.retained or result.get("journal_issue") or result.get("journal_close_issue"):
            result["state"] = "UNKNOWN_CLEANUP"
    if journal is None:
        print(json.dumps(result, ensure_ascii=True))
        return 2
    body = (json.dumps(result, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
    sdk.need(len(body) <= 16384, "R615_RECEIPT_WIDTH")
    api.budget.charge("publication_receipt_create_write_fsync_close", calls=4, write=len(body), tail=True)
    with OUTPUT.open("xb", buffering=0) as out:
        sdk.need(out.write(body) == len(body), "R615_RECEIPT_SHORT")
        os.fsync(out.fileno())
    print(json.dumps({"state": result["state"], "target_create_issued": result["target_create_issued"]}))
    return 0 if result["state"] == "PASS_PROTECTED_R615_PUBLICATION" else 2


if __name__ == "__main__":
    raise SystemExit(main())
