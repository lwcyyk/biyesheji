"""Independently check the three published files under the ordinary token."""

from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "G2_NATIVE_INPUT_V414_REBOUND_DRAFT_V1"
RESULT = PACKAGE / "publication.ordinary_readback.json"
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")


def digest(raw):
    return sha256(raw).hexdigest()


def source(path, expected, cap):
    with path.open("rb", buffering=0) as file:
        raw = file.read(cap + 1)
    assert len(raw) <= cap and digest(raw) == expected
    return raw


def main():
    assert not RESULT.exists()
    published = json.loads(source(PACKAGE / "publication.actual.json",
        "5336b399edecf5bcb515275cfd6992154530e77cdee6f062bb39e3ad613db6b8", 65536))
    plan = json.loads(source(PACKAGE / "protected_publication.plan.json",
        "0cec65987523e432720d808412353c67a3bc6abcee47071db1c745fbbcded815", 8192))
    assert published["state"] == "PASS_THREE_PHYSICAL_CODE_COPIES" and len(published["objects"]) == 3
    bound = {item["role"]: item for item in plan["targets"]}
    sdk_path = CODE / "cc02_windows_host_1a8397bec67994ad.py"
    sdk_src = source(sdk_path, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d", 262144)
    sdk = types.ModuleType("_g2_v414_ordinary_readback")
    sdk.__file__ = str(sdk_path)
    sys.modules[sdk.__name__] = sdk
    exec(compile(sdk_src, str(sdk_path), "exec"), sdk.__dict__)
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=256, tail_calls=32, work_read_bytes=1048576, tail_read_bytes=32768)
    api = sdk.Win32(sdk.new_budget(limits))
    result = {"state": "UNKNOWN_NO_RETRY", "objects": [], "ordinary_write_open_probes": [],
              "protected_content_writes": 0, "formal_native_starts": 0}
    try:
        api.budget.charge("GetCurrentProcess")
        pseudo = types.SimpleNamespace(value=api.GetCurrentProcess())
        token = result["token"] = api.token(pseudo)
        sdk.need(token["user_sid"] == sdk.OWNER_SID and token["type"] == 1 and not token["elevated"]
                 and not token["appcontainer"], "ORDINARY_PRIMARY_REQUIRED")
        for row in published["objects"]:
            expected = bound[row["role"]]
            path = Path(row["path"])
            sdk.need(str(path) == expected["target"] and path.parent == CODE
                     and row["bytes"] == expected["bytes"] and row["sha256"] == expected["sha256"],
                     "MATCHED_PUBLICATION_PLAN")
            facts, raw = api.file_bytes(path, row["bytes"], expected_id=row["identity"])
            sdk.need(len(raw) == row["bytes"] and digest(raw) == row["sha256"], "ORDINARY_BYTES")
            with api.open(path, 0x120089, share=1) as handle:
                final = api.identity(handle, path)
                descriptor = api.descriptor(handle)
            sdk.need(facts == final and descriptor["owner"] == "S-1-5-32-544"
                     and descriptor["protected"] and descriptor["sha256"] == row["descriptor_sha256"],
                     "ORDINARY_FILE_ID_AND_DACL")
            error = None
            try:
                with api.open(path, 0x40000000, share=3):
                    pass  # Request open access only.
            except OSError as problem:
                error = problem.winerror
            result["ordinary_write_open_probes"].append({"role": row["role"], "win32": error})
            sdk.need(error == 5, "ORDINARY_WRITE_OPEN_SHOULD_BE_DENIED")
            result["objects"].append({"role": row["role"], "path": str(path), "bytes": len(raw),
                                      "sha256": row["sha256"], "identity": facts["identity"],
                                      "descriptor_sha256": descriptor["sha256"]})
        result["state"] = "PASS_SAME_IDS_BYTES_AND_DACL_ORDINARY_WRITE_DENIED"
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    result["known_handles_final"] = api.budget.live_handles
    result["usage"] = api.budget.snapshot()
    if result["known_handles_final"]:
        result["state"] = "UNKNOWN_NO_RETRY"
    body = (json.dumps(result, ensure_ascii=True, indent=2) + "\n").encode()
    assert len(body) <= 65536
    with RESULT.open("xb", buffering=0) as target:
        assert target.write(body) == len(body)
        os.fsync(target.fileno())
    print(json.dumps({"state": result["state"], "objects": len(result["objects"]),
                      "known_handles_final": result["known_handles_final"]}))
    return 0 if result["state"].startswith("PASS") else 2


if __name__ == "__main__":
    sys.exit(main())
