"""Independent, read-only verification of the exact R56 publication."""
import argparse
import ctypes as c
from ctypes import wintypes as w
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import sys
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
PROFILES = {"V941": (HERE, '0a80da656fffc05b5004f13d93985b2e32ec54f0409343bfc6e85534457b96b8', None, 'G2_R56_DIRECT_SOURCE_V941', 370391)}


def digest(data):
    return hashlib.sha256(data).hexdigest()

def bounded(path, maximum, expected=None):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(maximum + 1)
    if len(raw) > maximum or (expected is not None and digest(raw) != expected):
        raise ValueError("READBACK_INPUT_LENGTH_OR_DIGEST")
    return raw

def files_for(plan, publication, root, payload, plan_sha):
    if (publication.get("state") != "PREPARED_READONLY_RUNTIME_TREE" or
            publication.get("plan_sha256") != plan_sha or
            publication.get("tracked_handles_after") != 0 or publication.get("cleanup_issues") != [] or
            publication.get("retained_unknown_objects") != 0 or
            Path(plan["target_root"]) != root or Path(publication["target_root"]) != root):
        raise ValueError("PUBLICATION_RESULT_UNQUALIFIED")
    planned, observed = plan["source_files"], publication["files"]
    if (len(planned) != 22 or len(observed) != 22 or sum(row["bytes"] for row in planned) != payload or
            len(publication["directories"]) != 1 or Path(publication["directories"][0]["path"]) != root):
        raise ValueError("PUBLICATION_EXACT_SHAPE")
    by_name = {}
    for row in observed:
        name = row["relative"]
        if name.casefold() in by_name:
            raise ValueError("PUBLICATION_DUPLICATE_OBJECT")
        by_name[name.casefold()] = row
    output = []
    for row in planned:
        name = row["relative"]
        leaf = PureWindowsPath(name)
        if leaf.is_absolute() or leaf.drive or len(leaf.parts) != 1 or (leaf.name != name) or ":" in name:
            raise ValueError("READBACK_LEAF_SCOPE")
        record = by_name.pop(name.casefold())
        path = root / name
        if (Path(row["target"]) != path or Path(record["path"]) != path or
                (record["bytes"], record["sha256"]) != (row["bytes"], row["sha256"])):
            raise ValueError("PUBLICATION_ROWS_DO_NOT_MATCH_PLAN")
        output.append((path, record))
    return output

def read_objects(sdk, api, plan, publication, root, entries, operator):
    def public_descriptor(handle, expected):
        sd = api.descriptor(handle)
        allowed = api.allowed_mask(sd["raw"], operator)
        if (sd["owner"] != "S-1-5-32-544" or not sd["protected"] or
                allowed & 0xD0156 or allowed & 0x21 != 0x21 or
                sd["sha256"] != expected["descriptor_sha256"] or
                allowed != expected["ordinary_maximum"]):
            raise ValueError("INDEPENDENT_ORDINARY_ACCESS")
        return {"owner": sd["owner"], "protected": sd["protected"],
                "ordinary_maximum": allowed, "descriptor_sha256": sd["sha256"]}

    rows = []
    with ExitStack() as scope:
        parent = scope.enter_context(api.open(root.parent, 0x20080, directory=True, share=3))
        inspected_parent = api.identity(parent, root.parent, directory=True)
        if inspected_parent["identity"] != plan["expected_parent_identity"]:
            raise ValueError("READBACK_PARENT_CHANGED")
        directory = scope.enter_context(api.open(root, 0x120081, directory=True, share=3))
        before_dir = api.identity(directory, root, directory=True)
        expected_dir = publication["directories"][0]
        if before_dir["identity"] != expected_dir["identity"]:
            raise ValueError("READBACK_DIRECTORY_CHANGED")
        directory_acl = public_descriptor(directory, expected_dir)
        expected_names = {path.name for path, _ in entries}
        api.budget.charge("enumerate_own_published_directory")
        actual_names = set()
        with os.scandir(root) as scanned:
            for item in scanned:
                api.budget.charge("named_bounded_directory_entry")
                if len(actual_names) >= len(expected_names) or item.name not in expected_names:
                    raise ValueError("READBACK_EXTRA_ENTRY")
                actual_names.add(item.name)
        if actual_names != expected_names:
            raise ValueError("READBACK_INCOMPLETE_DIRECTORY")
        pinned = []
        for path, expected in entries:
            handle = scope.enter_context(api.open(path, 0x80020080, share=1))
            before = api.identity(handle, path)
            if (before["identity"], before["bytes"]) != (expected["identity"], expected["bytes"]):
                raise ValueError("READBACK_PHYSICAL_OBJECT_CHANGED")
            acl = public_descriptor(handle, expected)
            left = before["bytes"]
            hasher = hashlib.sha256()
            while left:
                ask = min(left, 65536)
                raw = api.read(handle, ask)
                if len(raw) != ask:
                    raise ValueError("READBACK_SHORT_READ")
                hasher.update(raw)
                left -= ask
            if api.read(handle, 1) or hasher.hexdigest() != expected["sha256"]:
                raise ValueError("READBACK_CONTENT_OR_EOF_CHANGED")
            pinned.append((path, handle, before))
            rows.append({"path": str(path), **before, **acl, "sha256": hasher.hexdigest(), "EOF": True})
        for path, handle, before in pinned:
            if api.identity(handle, path) != before:
                raise ValueError("READBACK_END_OBJECT_CHANGED")
        if api.identity(parent, root.parent, directory=True) != inspected_parent or api.identity(directory, root, directory=True) != before_dir:
            raise ValueError("READBACK_DIRECTORY_REBIND")
    return {"parent": inspected_parent, "directory": before_dir | directory_acl, "files": rows}

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("profile", choices=tuple(PROFILES))
    name = parser.parse_args().profile
    home, plan_sha, actual_sha, leaf, payload = PROFILES[name]
    terminal_path=HERE/"launch.actual.json"
    if not terminal_path.is_file():
        raise ValueError("V941_ORIGINAL_PUBLICATION_TERMINAL_PENDING")
    if (HERE/"independent_readback.actual.json").exists():
        raise ValueError("V941_INDEPENDENT_READBACK_ALREADY_RECORDED")
    terminal=json.loads(bounded(terminal_path,65536))
    if (terminal["state"]!="PREPARATION_PROCESS_TERMINAL_AND_PUBLICATION_MATCHED" or terminal["exit_code"]!=0
            or not terminal["original_identity_confirmed"] or not terminal["original_handle_closed"]
            or not terminal["publication_matched"] or terminal["formal_starts"]!=0):
        raise ValueError("V941_ORIGINAL_PUBLICATION_TERMINAL_UNCONFIRMED")
    slot=json.loads(bounded(HERE/"launch.slot.json",8192,terminal["slot"]["sha256"]))
    if slot.get("console_identity") != {"pid":14520,"created":"134413599898703617","exited":"0"}:
        raise ValueError("V941_READBACK_CONSOLE_SCOPE")
    if slot.get("publisher_sha256")!="e122d245c2866386be6aa70ffe43721f63b05de026721ad4310b3e5e5bbf4d8e":
        raise ValueError("V941_READBACK_PUBLISHER_SCOPE")
    if slot["plan_sha256"]!=plan_sha:
        raise ValueError("V941_ORIGINAL_PLAN_CHANGED")
    for lane in ("stdout","stderr"):
        row=terminal["streams"][lane]
        path=HERE/(lane+".raw")
        body=bounded(path,32768,row["sha256"])
        if str(path)!=row["path"] or len(body)!=row["bytes"] or not row["EOF"] or row["issue"] is not None:
            raise ValueError("V941_ORIGINAL_STREAM_UNCONFIRMED")
    actual_sha=terminal["publication"]["sha256"]
    plan_raw = bounded(home / "plan.json", 16384, plan_sha)
    original = bounded(home / "publication.actual.json", 262144, actual_sha)
    plan, publication = json.loads(plan_raw), json.loads(original)
    sdk_raw = bounded(SDK, 187148, SDK_SHA)
    sdk = types.ModuleType("_g2_v464_verified_readback_sdk")
    sdk.__file__ = str(SDK)
    sys.modules[sdk.__name__] = sdk
    exec(compile(sdk_raw, str(SDK), "exec"), sdk.__dict__)
    root = sdk.CODE_ROOT / leaf
    entries = files_for(plan, publication, root, payload, plan_sha)
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=1000, work_read_bytes=1048576, tail_calls=128, tail_read_bytes=131072)
    limits["R3"].update(handles=32, named_bytes=524288)
    limits["R8"].update(work_seconds=15, tail_seconds=5)
    api = sdk.Win32(sdk.new_budget(limits))
    process = types.SimpleNamespace(value=api.GetCurrentProcess())
    facts = api.fingerprint(process, expected_pid=os.getpid())
    token = api.token(process)
    sdk.need(token == {"user_sid": sdk.OWNER_SID,"type":1,"elevated":0,"appcontainer":False,
                      "package_sid":None,"capability_count":0},"V464_QUALIFIED_ORDINARY_TOKEN")
    first = w.HANDLE()
    api.budget.charge("open_own_primary_query_duplicate")
    api.win(api.OpenProcessToken(process.value, 0x0a, c.byref(first)), "ordinary current primary")
    with sdk.OwnedHandle(api, first.value, "own_ordinary_primary") as primary:
        second = w.HANDLE()
        api.budget.charge("duplicate_own_identification_token")
        api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, c.byref(second)), "ordinary identification")
        with sdk.OwnedHandle(api, second.value, "ordinary_independent_access") as ordinary:
            objects = read_objects(sdk, api, plan, publication, root, entries, ordinary)
    sdk.need(api.budget.live_handles == 0 and not api.budget.retained, "V464_HANDLES_RELEASED")
    verdict = {"state":"PASS_SCOPED_ORDINARY_PHYSICAL_READBACK","profile":name,
        "publication_digest":digest(original),"plan_digest":digest(plan_raw),"observer":facts,"token":token,
        "objects":objects,"named_budget":api.budget.snapshot(),"named_requests":api.budget.request_account(),
        "protected_writes":0,"project_code_imported":False,"formal_R56_starts":0,
        "scope":"This ordinary readback validates physical objects, not the publisher's original process or formal runtime custody."}
    encoded=(json.dumps(verdict,indent=2,ensure_ascii=False)+"\n").encode("utf-8")
    if len(encoded)>65536:raise ValueError("V464_OUTPUT_WIDTH")
    with (HERE/"independent_readback.actual.json").open("xb") as output:
        if output.write(encoded)!=len(encoded):raise OSError("V941_READBACK_SHORT_WRITE")
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()

if __name__ == "__main__":
    main()
