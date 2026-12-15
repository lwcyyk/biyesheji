"""Independent readback of the R47 runtime plus the R478 successor file."""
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
OLD = HERE.parent / "G2_V468_R47_APPROVED_PREPARATION_V1"
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
PLAN_SHA = "e6493da64987dfb403c9dbdc74006638f06bf9d3cec719dc12a0b48eaabae59e"
ROOT = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def bounded(path, cap, expected=None):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(cap + 1)
    if len(raw) > cap or (expected is not None and sha(raw) != expected):
        raise ValueError("R47_READBACK_INPUT")
    return raw

def receipt_inputs():
    plan_raw = bounded(OLD / "plan.json", 65536, PLAN_SHA)
    plan = json.loads(plan_raw)
    handoff = json.loads(bounded(OLD / "launch.actual.json", 65536))
    if (Path(plan["target_root"]) != ROOT or plan["files"] != 129 or
            plan["payload_bytes"] != 20774150 or len(plan["directories"]) != 14 or
            handoff.get("state") != "PREPARATION_PROCESS_TERMINAL_AND_PUBLICATION_MATCHED" or
            handoff.get("exit_code") != 0 or handoff.get("original_identity_confirmed") is not True or
            handoff.get("original_handle_closed") is not True or handoff.get("publication_matched") is not True):
        raise ValueError("R47_PREPARATION_NOT_CONCLUSIVE")
    for channel in ("stdout", "stderr"):
        row = handoff["streams"][channel]
        path = OLD / (channel + ".raw")
        body = bounded(path, 32768, row["sha256"])
        if Path(row["path"]) != path or len(body) != row["bytes"] or row["EOF"] is not True or row["issue"] is not None:
            raise ValueError("R47_PREPARATION_STREAM")
    pub_raw = bounded(OLD / "publication.actual.json", 262144, handoff["publication"]["sha256"])
    pub = json.loads(pub_raw)
    if (len(pub_raw) != handoff["publication"]["bytes"] or pub.get("plan_sha256") != PLAN_SHA or
            pub.get("state") != "PREPARED_READONLY_RUNTIME_TREE" or Path(pub["target_root"]) != ROOT or
            pub.get("tracked_handles_after") != 0 or pub.get("retained_unknown_objects") != 0 or
            pub.get("cleanup_issues") != []):
        raise ValueError("R47_PUBLICATION_CUSTODY")

    launch = json.loads(bounded(HERE / "launch.actual.json", 65536))
    if (launch.get("state") != "R478_PUBLICATION_PROCESS_TERMINAL_AND_RECEIPT_MATCHED" or
            launch.get("exit_code") != 0 or launch.get("original_identity_confirmed") is not True or
            launch.get("original_handle_closed") is not True or launch.get("publication_matched") is not True):
        raise ValueError("R478_LAUNCH_NOT_CONCLUSIVE")
    for channel in ("stdout", "stderr"):
        row = launch["streams"][channel]
        path = HERE / (channel + ".raw")
        body = bounded(path, 32768, row["sha256"])
        if Path(row["path"]) != path or len(body) != row["bytes"] or row["EOF"] is not True or row["issue"] is not None:
            raise ValueError("R478_PUBLICATION_STREAM")
    receipt_raw = bounded(HERE / "publication.actual.json", 16384, launch["publication"]["sha256"])
    receipt = json.loads(receipt_raw)
    if (len(receipt_raw) != launch["publication"]["bytes"] or
            receipt.get("state") != "PASS_PROTECTED_R478_PUBLICATION" or
            receipt.get("target_create_issued") != 1 or receipt.get("target_EOF") is not True or
            receipt.get("same_target_identity") is not True or receipt.get("issue") is not None or
            receipt["named_budget_before_receipt"]["live_handles"] != 0):
        raise ValueError("R478_PUBLICATION_INCONCLUSIVE")
    target = receipt["target"]
    relative = r"r47_code\run_dsat_poison28_supervisor_r478.py"
    path = ROOT.joinpath(*PureWindowsPath(relative).parts)
    digest = "713ec86a7e3257436f86db772d04731d59a927a1fb9b6d296dbedeb96edfdd29"
    if (target["path"] != str(path) or target["bytes"] != 85687 or receipt["target_sha256"] != digest or
            target["descriptor_sha256"] != "226a6add4c98313094c94a82945235a9c4a03bf7ba46659b746d5d199ef812b2" or
            target["ordinary_maximum"] != 1179817 or len(target["identity"]) != 48):
        raise ValueError("R478_PUBLICATION_TARGET")
    plan["source_files"].append({"relative": relative, "target": str(path), "bytes": 85687, "sha256": digest})
    pub["files"].append({**target, "relative": relative, "sha256": digest})
    return plan, pub, sha(pub_raw), sha(receipt_raw)

def exact_objects(plan,pub):
    published = {Path(row["path"]):row for row in pub["files"]}
    directories = {Path(row["path"]):row for row in pub["directories"]}
    expected = {}
    for item in plan["source_files"]:
        rel = PureWindowsPath(item["relative"])
        if rel.is_absolute() or rel.drive or not rel.parts or any(x in (".","..") or ":" in x for x in rel.parts):
            raise ValueError("R47_READBACK_LEAF")
        path=ROOT.joinpath(*rel.parts)
        if path in expected or path!=Path(item["target"]):
            raise ValueError("R47_READBACK_ALIAS")
        expected[path]=item
    if (len(published)!=len(pub["files"]) or len(directories)!=len(pub["directories"]) or
            len(expected)!=130 or set(expected)!=set(published) or
            set(directories)!={Path(x) for x in plan["directories"]} or len(directories)!=14 or
            ROOT not in directories or any(not p.is_relative_to(ROOT) for p in directories)):
        raise ValueError("R47_READBACK_SHAPE")
    for path, row in published.items():
        if (row["bytes"],row["sha256"]) != (expected[path]["bytes"],expected[path]["sha256"]):
            raise ValueError("R47_READBACK_ROW")
    return published,directories

def verify_objects(api, plan, files, directories, ordinary):
    def access(handle, row):
        sd = api.descriptor(handle)
        mask = api.allowed_mask(sd["raw"], ordinary)
        if (sd["owner"] != "S-1-5-32-544" or not sd["protected"] or mask & 0xD0156 or
                mask & 0x21 != 0x21 or sd["sha256"] != row["descriptor_sha256"] or mask != row["ordinary_maximum"]):
            raise ValueError("R47_DACL_OR_ACCESS_CHANGED")
        return {"owner":sd["owner"],"ordinary_maximum":mask,"descriptor_sha256":sd["sha256"]}
    with ExitStack() as retained:
        parent=retained.enter_context(api.open(ROOT.parent,0x20080,directory=True,share=3))
        parent_id=api.identity(parent,ROOT.parent,directory=True)
        if parent_id["identity"]!=plan["expected_parent_identity"]:
            raise ValueError("R47_READBACK_PARENT")
        pinned=[]
        output=[]
        children={path:set() for path in directories}
        for path in (*directories,*files):
            if path!=ROOT:
                children[path.parent].add(path.name)

        for path,expected in directories.items():
            handle=retained.enter_context(api.open(path,0x120081,directory=True,share=3))
            fact=api.identity(handle,path,directory=True)
            if fact["identity"]!=expected["identity"]:
                raise ValueError("R47_READBACK_DIRECTORY")
            acl=access(handle,expected)
            api.budget.charge("list_named_publication_directory")
            names=set()
            with os.scandir(path) as listing:
                for item in listing:
                    api.budget.charge("check_named_publication_entry")
                    if item.name not in children[path] or item.name in names:
                        raise ValueError("R47_READBACK_UNEXPECTED_ENTRY")
                    names.add(item.name)
            if names!=children[path]:
                raise ValueError("R47_READBACK_MISSING_ENTRY")
            pinned.append((path,handle,fact,True))
            output.append({"path":str(path),**fact,**acl})
        for path,expected in files.items():
            handle=retained.enter_context(api.open(path,0x80020080,share=1))
            fact=api.identity(handle,path)
            if (fact["identity"],fact["bytes"]) != (expected["identity"],expected["bytes"]):
                raise ValueError("R47_READBACK_FILE_ID")
            acl=access(handle,expected)
            remaining=fact["bytes"]
            hasher=hashlib.sha256()
            while remaining:
                ask=min(65536,remaining)
                raw=api.read(handle,ask)
                if len(raw)!=ask:
                    raise ValueError("R47_READBACK_SHORT")
                hasher.update(raw)
                remaining-=ask
            if api.read(handle,1) or hasher.hexdigest()!=expected["sha256"]:
                raise ValueError("R47_READBACK_BYTES_OR_EOF")
            pinned.append((path,handle,fact,False))
            output.append({"path":str(path),**fact,**acl,"sha256":hasher.hexdigest(),"EOF":True})
        for path,handle,before,is_directory in pinned:
            if api.identity(handle,path,directory=is_directory)!=before:
                raise ValueError("R47_READBACK_FINAL_ID")
        if api.identity(parent,ROOT.parent,directory=True)!=parent_id:
            raise ValueError("R47_READBACK_PARENT_CHANGED")
    return output

def main():
    plan,pub,body_sha,successor_sha=receipt_inputs()
    files,directories=exact_objects(plan,pub)
    sdk_raw=bounded(SDK,187148,"1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d")
    sdk=types.ModuleType("_g2_r47_v468_readonly_sdk")
    sdk.__file__=str(SDK)
    sys.modules[sdk.__name__]=sdk
    exec(compile(sdk_raw,str(SDK),"exec"),sdk.__dict__)
    limits=sdk.default_limits()
    limits["R2"].update(work_calls=8000,work_read_bytes=33030144)
    limits["R3"].update(handles=160,named_bytes=524288)
    api=sdk.Win32(sdk.new_budget(limits))
    process=types.SimpleNamespace(value=api.GetCurrentProcess())
    actor=api.fingerprint(process,expected_pid=os.getpid())
    tok=api.token(process)
    sdk.need(tok=={"user_sid":sdk.OWNER_SID,"type":1,"elevated":0,"appcontainer":False,
                  "package_sid":None,"capability_count":0},"R47_ACTUAL_ORDINARY_TOKEN")
    first=w.HANDLE()
    api.budget.charge("open_own_primary_query_duplicate")
    api.win(api.OpenProcessToken(process.value,0x0a,c.byref(first)),"current ordinary primary")
    with sdk.OwnedHandle(api,first.value,"own_ordinary") as primary:
        second=w.HANDLE()
        api.budget.charge("duplicate_own_identification_token")
        api.win(api.DuplicateTokenEx(primary.value,8,None,1,2,c.byref(second)),"independent identification")
        with sdk.OwnedHandle(api,second.value,"own_ordinary_access") as ordinary:
            objects=verify_objects(api,plan,files,directories,ordinary)
    sdk.need(api.budget.live_handles==0 and not api.budget.retained,"R47_READBACK_HANDLES")
    report={"state":"PASS_R47_SUCCESSOR_130_FILES_INDEPENDENT_ORDINARY_READBACK_ONLY","named_budget":api.budget.snapshot(),
        "observer":actor,"publication_sha256":body_sha,"successor_sha256":successor_sha,"objects":objects,"formal_starts":0,"protected_writes":0}
    data=(json.dumps(report,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
    if len(data)>131072:
        raise ValueError("R47_READBACK_REPORT_WIDTH")
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()

if __name__ == "__main__":
    main()
