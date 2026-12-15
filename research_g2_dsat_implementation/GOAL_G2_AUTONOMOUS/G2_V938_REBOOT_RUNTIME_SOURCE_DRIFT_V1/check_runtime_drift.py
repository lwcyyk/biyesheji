"""Compare only pinned runtime-catalogue paths after a Windows reboot."""

import _winapi as win
import ctypes as c
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import stat


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OUT = HERE/"runtime_source_drift.actual.json"
CAP = 128*1024*1024
ONE_FILE_CAP = 16*1024*1024


def exact(path, checksum):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==checksum,path
    return json.loads(raw),{"path":str(path),"bytes":len(raw),"sha256":checksum}


def observed_id(query, handle):
    data=(c.c_ubyte*24)()
    if not query(handle,18,data,len(data)):
        raise c.WinError(c.get_last_error())
    raw=bytes(data)
    return f"{int.from_bytes(raw[:8],'little'):016x}"+raw[8:].hex()


def inspect(query, path, expected, remaining):
    native=win.CreateFile(path,win.GENERIC_READ,1,0,win.OPEN_EXISTING,0x00200000,0)
    try:
        fd=msvcrt.open_osfhandle(native,os.O_RDONLY|os.O_BINARY|os.O_NOINHERIT)
    except BaseException:
        win.CloseHandle(native)
        raise
    try:
        file=os.fdopen(fd,"rb",buffering=0)
    except BaseException:
        os.close(fd)
        raise
    with file:
        before=os.fstat(fd)
        found={"identity":observed_id(query,native),"bytes":before.st_size,"links":before.st_nlink}
        assert stat.S_ISREG(before.st_mode) and not before.st_file_attributes & 0x400
        drift=any((row["identity"],row["bytes"],row.get("links",found["links"])) !=
                  (found["identity"],found["bytes"],found["links"]) for row in expected.values())
        requested=0
        if drift:
            assert 0<=before.st_size<=ONE_FILE_CAP and before.st_size+1<=remaining
            digest=sha256()
            left=before.st_size
            while left:
                width=min(left,65536)
                piece=file.read(width)
                requested+=width
                assert len(piece)==width
                digest.update(piece)
                left-=width
            assert file.read(1)==b""
            requested+=1
            found.update(sha256=digest.hexdigest(),EOF=True)
        after=os.fstat(fd)
        assert (after.st_size,after.st_mtime_ns,after.st_nlink)==(before.st_size,before.st_mtime_ns,before.st_nlink)
        assert observed_id(query,native)==found["identity"]
    return found,requested


def main():
    v909, v909_ref=exact(BASE/"G2_V909_R56_V903_RUNTIME_CATALOGUE_V1/runtime_catalogue.unapproved.json",
                        "ea266d21bac5040f05a798d923844a8d9da4b8bc4fceb22d88310404dccc641b")
    native,native_ref=exact(BASE/"G2_V892_NATIVE_PHYSICAL_ROSTER_REBIND_V1/UNAPPROVED_MANAGER_BASE_V891.json",
                                   "0a6881f480091b83c10dbc46b0528ddc75f5e8a6f3c8dd1862e7447fd2022b51")
    r56_readback,r56_ref=exact(BASE/"G2_V935_R56_V912_CONSOLE_REBIND_V1/independent_readback.actual.json",
                              "3de8867da29f0b006288ecf9fb43cd97226b2fe087694431cef9f22c50387715")
    assert r56_readback["state"]=="PASS_SCOPED_ORDINARY_PHYSICAL_READBACK" and not native["dispatch_enabled"]
    code_root=Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V903")
    actual_files={Path(row["path"]).name:row for row in r56_readback["objects"]["files"]}
    r56=[actual_files[Path(item["path"]).name] if Path(item["path"]).parent==code_root else item for item in v909["source_rows"]]
    rosters={"R56":r56,"Native":native["runtime_sources"]}
    assert len(rosters["R56"])==106 and len(rosters["Native"])==167
    rows={}
    for branch, roster in rosters.items():
        for item in roster:
            bucket=rows.setdefault(item["path"].casefold(),{"path":item["path"],"baselines":{}})
            assert branch not in bucket["baselines"]
            bucket["baselines"][branch]={key:item[key] for key in ("identity","bytes","sha256","links") if key in item}
    dll=c.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
    query=dll.GetFileInformationByHandleEx
    query.argtypes=[c.c_void_p,c.c_int,c.c_void_p,c.c_uint32]
    query.restype=c.c_int
    changed,unknown=[],[]
    remaining=CAP
    counts={branch:{"checked":0,"metadata_changed":0,"content_changed":0,"unknown":0} for branch in rosters}
    for item in rows.values():
        try:
            current,requested=inspect(query,item["path"],item["baselines"],remaining)
        except (OSError,AssertionError) as error:
            unknown.append({**item,"issue":{"type":type(error).__name__,"message":str(error)[:120]}})
            for branch in item["baselines"]:
                counts[branch]["unknown"]+=1
            continue
        remaining-=requested
        result={}
        for branch,prior in item["baselines"].items():
            counts[branch]["checked"]+=1
            if (prior["identity"],prior["bytes"],prior.get("links",current["links"])) != (
                current["identity"],current["bytes"],current["links"]):
                drift=current["sha256"]!=prior["sha256"]
                counts[branch]["metadata_changed"]+=1
                counts[branch]["content_changed"]+=int(drift)
                result[branch]="CONTENT_CHANGED" if drift else "METADATA_CHANGED_SAME_CONTENT"
        if result:
            changed.append({**item,"actual":current,"dispositions":result})
    apphelp=[row for row in changed if Path(row["path"]).name.casefold()=="apphelp.dll"]
    assert all(row["checked"]+row["unknown"]==len(rosters[branch]) for branch,row in counts.items())
    result={"schema":"g2-v938-reboot-runtime-source-drift/1",
            "state":"REBOOT_RUNTIME_DRIFT_OBSERVED" if changed else "SOURCE_METADATA_NO_DIVERGENCE_OBSERVED",
            "sources":{"V909":v909_ref,"V892":native_ref,"V935":r56_ref},
            "roster_counts":counts,"distinct_paths_checked_or_attempted":len(rows),"body_and_EOF_read_requests":CAP-remaining,
            "changed_originals":changed,"unknown_originals":unknown,"fixed_R56_apphelp_changes":apphelp,
            "unhashed_metadata_matches_not_credited":True,"formal_native_starts":0,"formal_R56_starts":0,
            "scope":"Same-handle metadata and only changed-path body verification. No runtime source approval or protected writes."}
    with OUT.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,indent=2,ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({"state":result["state"],"rosters":counts,"unique_paths":len(rows),
                      "fixed_apphelp_changed":bool(apphelp),"body_and_EOF":CAP-remaining}))


if __name__=="__main__":
    main()
