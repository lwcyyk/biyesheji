"""Inspect the fixed R47 runtime catalogue in one ordinary read-only source window."""

import _winapi as win
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import stat
import subprocess


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
SYSTEM=Path(r"C:\Windows\System32")
R47=Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1")
FIELDS=("identity","bytes","sha256")
MAX_BODY_AND_EOF=64*1024*1024


def document(path, checksum):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==checksum,path
    return json.loads(raw),{"path":str(path),"bytes":len(raw),"sha256":checksum}


def key(path):
    return str(Path(path)).casefold()


def open_read(stack,path):
    handle=win.CreateFile(str(path),win.GENERIC_READ,1,0,win.OPEN_EXISTING,0x00200000,0)
    try:
        fd=msvcrt.open_osfhandle(handle,os.O_RDONLY|os.O_BINARY|os.O_NOINHERIT)
    except BaseException:
        win.CloseHandle(handle)
        raise
    try:
        file=stack.enter_context(os.fdopen(fd,"rb",buffering=0))
    except BaseException:
        os.close(fd)
        raise
    return handle,file


def identity(query,handle):
    serial=(ctypes.c_ubyte*24)()
    if not query(handle,18,serial,len(serial)):
        raise ctypes.WinError(ctypes.get_last_error())
    raw=bytes(serial)
    return f"{int.from_bytes(raw[:8],'little'):016x}"+raw[8:].hex()


def stamp(info):
    return (info.st_size,info.st_mtime_ns,info.st_nlink,info.st_mode,
            getattr(info,"st_file_attributes",0))


def crypt32_catalog(path):
    assert path == SYSTEM/"CRYPT32.dll"
    shell=SYSTEM/"WindowsPowerShell/v1.0/powershell.exe"
    query=r"""
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
Import-Module (Join-Path $PSHOME 'Modules/Microsoft.PowerShell.Security/Microsoft.PowerShell.Security.psd1')
Import-Module (Join-Path $PSHOME 'Modules/Microsoft.PowerShell.Utility/Microsoft.PowerShell.Utility.psd1')
$s=Get-AuthenticodeSignature -LiteralPath 'C:\Windows\System32\CRYPT32.dll'
[pscustomobject]@{path=$s.Path;status=$s.Status.ToString();type=$s.SignatureType.ToString();os_binary=$s.IsOSBinary;
    subject=$s.SignerCertificate.Subject;thumbprint=$s.SignerCertificate.Thumbprint} | ConvertTo-Json -Compress
"""
    result=subprocess.run([str(shell),"-NoProfile","-NonInteractive","-Command",query],timeout=15,
                          capture_output=True,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    evidence=json.loads(result.stdout)
    assert key(evidence["path"])==key(path) and evidence["status"]=="Valid" and evidence["type"]=="Catalog"
    assert evidence["os_binary"] is True and "O=Microsoft Corporation" in evidence["subject"]
    assert len(evidence["thumbprint"])==40
    return evidence


def main():
    prior_stop, prior_stop_ref=document(BASE/"G2_V954_R47_CURRENT_RUNTIME_ORIGINALS_AUDIT_V1/runtime_source_window.unapproved.json",
                                       "436e1915ab73e67914d1fd2953620f07ab0e057c766bb917698e79aa3b461393")
    assert prior_stop["state"]=="R47_CURRENT_SOURCE_READONLY_REFUSAL"
    assert Path(prior_stop["issue"]["path"])==SYSTEM/"CRYPT32.dll"
    historic, prior= document(BASE/"G2_V853_R47_OUTER_RUNTIME_SOURCE_CUSTODY_V1/source_guard.actual.json",
                             "65f1631350c3e81a3a130c955149449d7b8d90453a13bf0930a3b6482d7a0f5f")
    frozen,policy_ref=document(BASE.parent/"2026-12-08_r849/supervisor.policy.unapproved.json",
                               "7c319682a647cb67eb079a725ae60945fb6662ade3308c4fe079e81a2fb7a63c")
    windows, provenance=document(BASE/"G2_V939_CURRENT_WINDOWS_SOURCE_PROVENANCE_V1/current_windows_provenance.actual.json",
                                 "040ba50b8a519b9c796437022059a1e3cf56f2a5847de68846fb88e8a3b0aa3a")
    assert not frozen["approved"] and not frozen["execution_authorized"] and frozen["runtime_origin_lock"] is None
    assert historic["state"]=="PASS_PROTECTED_PREFLIGHT_RUNTIME_ORIGINALS_HELD" and historic["formal_starts"]==0
    baseline=historic["runtime_sources"]
    assert len(baseline)==len({key(row["path"]) for row in baseline})==152
    qualified={key(row["path"]):row for row in windows["source_objects"]}
    assert len(qualified)==19 and all(row["signature"]["status"]=="Valid" and row["signature"]["type"]=="Catalog"
                                     for row in qualified.values())
    expected=[]
    for row in baseline:
        path=Path(row["path"])
        assert path.is_absolute() and (path.is_relative_to(R47) or path.parent==SYSTEM)
        update=qualified.get(key(path))
        if update is not None:
            assert path.parent==SYSTEM
        selected=update if update is not None else row
        if path==SYSTEM/"CRYPT32.dll":
            assert update is None
            selected=None
        expected.append((path,row,selected))

    kernel=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
    query=kernel.GetFileInformationByHandleEx
    query.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32]
    query.restype=ctypes.c_int
    originals=[]
    requests=0
    reads=0
    inspected=[]
    changes=[]
    target=None
    issue=None
    try:
        with ExitStack() as stack:
            for path,previous,current in expected:
                target=str(path)
                handle,stream=open_read(stack,path)
                before=os.fstat(stream.fileno())
                assert stat.S_ISREG(before.st_mode) and not before.st_file_attributes&0x400
                actual_id=identity(query,handle)
                if current is not None:
                    assert actual_id==current["identity"] and before.st_size==current["bytes"],"R47_CURRENT_SOURCE_SHAPE"
                    if "links" in current:
                        assert before.st_nlink==current["links"],"R47_CURRENT_SOURCE_LINKS"
                assert requests+before.st_size+1<=MAX_BODY_AND_EOF,"R47_AUDIT_READ_BOUND"
                left=before.st_size
                digest=sha256()
                while left:
                    width=min(left,65536)
                    requests+=width
                    reads+=1
                    data=stream.read(width)
                    assert len(data)==width,"R47_CURRENT_SOURCE_SHORT"
                    digest.update(data)
                    left-=width
                requests+=1
                reads+=1
                assert stream.read(1)==b"","R47_CURRENT_SOURCE_EOF"
                signature=None
                if current is None:
                    signature=crypt32_catalog(path)
                    assert identity(query,handle)==actual_id and stamp(os.fstat(stream.fileno()))==stamp(before)
                else:
                    assert digest.hexdigest()==current["sha256"],"R47_CURRENT_SOURCE_CONTENT"
                row={"path":target,"identity":actual_id,"bytes":before.st_size,"sha256":digest.hexdigest(),
                     "links":before.st_nlink,"eof":True}
                if signature is not None:
                    row["current_catalog_signature"]=signature
                originals.append((handle,stream,stamp(before),row))
                inspected.append(row)
                if any(row[k]!=previous[k] for k in FIELDS):
                    assert key(path) in qualified or signature is not None
                    changes.append({"path":target,"historical":{k:previous[k] for k in FIELDS},
                                    "current":{k:row[k] for k in FIELDS},"catalog_signed_from_V939":True})
            for handle,stream,before,row in originals:
                target=row["path"]
                assert stamp(os.fstat(stream.fileno()))==before and identity(query,handle)==row["identity"],"R47_WINDOW_DRIFT"
                row["same_original_at_end"]=True
    except (AssertionError,OSError,subprocess.SubprocessError) as error:
        issue={"path":target,"type":type(error).__name__,"message":str(error)[:250]}

    current_state="CURRENT_R47_152_ORIGINALS_READONLY_WINDOW_PASS" if issue is None else "R47_CURRENT_SOURCE_READONLY_REFUSAL"
    if issue is None:
        assert len(inspected)==152 and all(row["same_original_at_end"] for row in inspected)
        assert requests==sum(row["bytes"]+1 for row in inspected)
    assert all(stream.closed for _,stream,_,_ in originals)
    old_requests=historic["guard_measure"]["body_and_eof_requested"]
    result={"schema":"g2-v954-r47-current-runtime-originals-audit/1","state":current_state,
            "basis":{"historical_held_window":prior,"current_signed_Windows_provenance":provenance,"policy_unapproved":policy_ref,"prior_readonly_refusal":prior_stop_ref},
            "current_runtime_sources":inspected,"current_catalogue_size":len(inspected),"changes":changes,
            "current_body_and_EOF_requests":requests,"current_body_and_EOF_calls":reads,
            "conditional_named_read_request_delta":requests-old_requests if issue is None else None,
            "originals_closed":True,"issue":issue,"new_role_starts":0,"protected_writes":0,
            "formal_R47":"NOT_RUN","formal_native_starts":0,"formal_native_remaining":1,
            "formal_runtime_origin_lock_issued":False,"formal_resource_values_approved":False}
    out=HERE/"runtime_source_window.unapproved.json"
    with out.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,indent=2,ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({"state":current_state,"current_sources":len(inspected),"updated_Windows_sources":len(changes),
                      "requests":requests,"calls":reads,"conditional_delta":result["conditional_named_read_request_delta"],
                      "issue":issue,"SHA256":sha256(out.read_bytes()).hexdigest()},ensure_ascii=False))
    return 0 if issue is None else 2


if __name__=="__main__":
    raise SystemExit(main())
