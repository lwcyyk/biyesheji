"""Verify current Windows originals and rebind only the affected unapproved Native rows."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import subprocess


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WINDOWS = Path(r"C:\Windows")
PS = WINDOWS / "System32/WindowsPowerShell/v1.0/powershell.exe"
FSUTIL = WINDOWS / "System32/fsutil.exe"
APPHELP = WINDOWS / "System32/apphelp.dll"
DRIFT = BASE / "G2_V938_REBOOT_RUNTIME_SOURCE_DRIFT_V1/runtime_source_drift.actual.json"
OLD = BASE / "G2_V892_NATIVE_PHYSICAL_ROSTER_REBIND_V1/UNAPPROVED_MANAGER_BASE_V891.json"


def path_key(path):
    return str(PureWindowsPath(path)).casefold()


def pin(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest, path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":digest}


def save(name, document):
    path=HERE/name
    payload=(json.dumps(document,ensure_ascii=False,indent=2)+"\n").encode()
    with path.open("xb") as stream:
        assert stream.write(payload) == len(payload)
    return {"path":str(path),"bytes":len(payload),"sha256":sha256(payload).hexdigest()}


def get_signatures(paths):
    assert len(paths) == 19 and all(path.parent == WINDOWS/"System32" for path in paths)
    quoted = ",".join("'" + str(path).replace("'","''") + "'" for path in paths)
    script = """
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
Import-Module (Join-Path $PSHOME 'Modules/Microsoft.PowerShell.Security/Microsoft.PowerShell.Security.psd1')
Import-Module (Join-Path $PSHOME 'Modules/Microsoft.PowerShell.Utility/Microsoft.PowerShell.Utility.psd1')
$rows=@(Get-AuthenticodeSignature -LiteralPath @(%s) | ForEach-Object {
    [pscustomobject]@{path=$_.Path;status=$_.Status.ToString();type=$_.SignatureType.ToString();
                      os_binary=$_.IsOSBinary;subject=$_.SignerCertificate.Subject;
                      issuer=$_.SignerCertificate.Issuer;thumbprint=$_.SignerCertificate.Thumbprint}
})
ConvertTo-Json -InputObject $rows -Compress
""" % quoted
    proc=subprocess.run([str(PS),"-NoProfile","-NonInteractive","-Command",script],capture_output=True,
                        timeout=30,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    observed=json.loads(proc.stdout)
    assert len(observed)==len(paths) and {path_key(row["path"]) for row in observed}=={path_key(path) for path in paths}
    assert all(row["status"]=="Valid" and row["os_binary"] is True and "O=Microsoft Corporation" in row["subject"]
               and row["type"]=="Catalog" and len(row["thumbprint"])==40 for row in observed)
    return {path_key(row["path"]):row for row in observed}


def apphelp_names(api, support, held, expected):
    proc=subprocess.run([str(FSUTIL),"hardlink","list",str(APPHELP)],capture_output=True,
                        timeout=8,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    names=[Path("C:"+line) for line in proc.stdout.decode("ascii").splitlines() if line]
    assert len(names)==2 and APPHELP in names
    alternative,=(path for path in names if path!=APPHELP)
    assert alternative.parent.parent==WINDOWS/"WinSxS" and alternative.name.casefold()=="apphelp.dll"
    alternate=held.enter_context(api.open(alternative,0x80020080,share=1))
    actual=api.identity(alternate,alternative,require_unique_link=False)
    assert actual["identity"]==expected["identity"] and actual["bytes"]==expected["bytes"]
    api.source_end_identity(alternate,actual)
    return names


def open_verified_sources(observed, helper):
    support,sdk,api=helper["api_for_reading"]()
    names=[Path(row["path"]) for row in observed]
    with support.ordinary_actor(sdk,api) as (actor,ordinary), ExitStack() as held:
        original_rows=[]
        for row,path in zip(observed,names,strict=True):
            assert path.parent==WINDOWS/"System32"
            handle=held.enter_context(api.open(path,0x80020080,share=1))
            facts=api.identity(handle,path,require_unique_link=False)
            expected=row["actual"]
            assert all(facts[k]==expected[k] for k in ("identity","bytes"))
            links=helper["links"](sdk,api,handle)
            assert links==expected["links"]
            descriptor=api.descriptor(handle)
            ordinary_mask=api.allowed_mask(descriptor["raw"],ordinary)
            assert descriptor["owner"] in helper["OWNERS"] and not ordinary_mask&0xD0156
            assert support.hash_exact(api,handle,facts["bytes"])==expected["sha256"]
            original_rows.append((handle,facts,{"path":str(path),**expected,"owner":descriptor["owner"],
                                  "dacl_protected":descriptor["protected"],"descriptor_sha256":descriptor["sha256"],
                                  "ordinary_maximum":ordinary_mask,"dispositions":row["dispositions"]}))
        signatures=get_signatures(names)
        apphelp=next(row for _,_,row in original_rows if Path(row["path"])==APPHELP)
        assert apphelp["links"]==2
        link_names=apphelp_names(api,support,held,apphelp)
        for handle,facts,row in original_rows:
            api.source_end_identity(handle,facts)
            assert helper["links"](sdk,api,handle)==row["links"]
            row["signature"]=signatures[path_key(row["path"])]
        assert len({row["identity"] for _,_,row in original_rows})==19 and all(not handle.closed for handle,_,_ in original_rows)
    assert api.budget.live_handles==0 and api.budget.write_requests==0
    return {"ordinary_actor":actor,"source_objects":[row for _,_,row in original_rows],"meter":api.budget.snapshot(),
            "apphelp_link_names":[str(path) for path in link_names],"all_originals_closed":True,
            "ordinary_validation_subprocesses":2,"scope":"Windows catalog signature validation while original handles are retained."}


def rebind(old, observations, drift):
    changed={path_key(row["path"]):row for row in observations if "Native" in row["dispositions"]}
    baseline={path_key(row["path"]):row["baselines"]["Native"] for row in drift if "Native" in row["baselines"]}
    original=old["runtime_sources"]
    assert len(original)==old["runtime_source_count"]==167 and len(changed)==18
    assert all(value is None for value in old["formal_approved_resources"].values())
    assert old["manager_limits"] is None and old["dispatch_enabled"] is False
    edits=[]
    new=[]
    for row in original:
        key=path_key(row["path"])
        if key not in changed:
            new.append(row)
            continue
        assert all(row[field]==baseline[key][field] for field in ("identity","bytes","sha256"))
        now={**row,**{field:changed[key][field] for field in ("identity","bytes","sha256")}}
        new.append(now)
        edits.append({"old":row,"current":now})
    assert len(edits)==18 and len({row["identity"] for row in new})==167
    for table in ("observer_source_records","command_codec_objects","protected_role_objects"):
        assert not {path_key(row["path"]) for row in old[table]} & changed.keys()
    planned={**old,"runtime_sources":new}
    assert {field for field in old if old[field]!=planned[field]}=={"runtime_sources"}
    return planned,edits


def main():
    drift_raw,drift_ref=pin(DRIFT,"63652b772fbb205f38877a7ae3a95155d3f29b0b6c9ddcd216e8237c4a09c967")
    draft_raw,prior_ref=pin(OLD,"0a6881f480091b83c10dbc46b0528ddc75f5e8a6f3c8dd1862e7447fd2022b51")
    helper_path=BASE/"G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py"
    code,helper_ref=pin(helper_path,"21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7")
    helper={"__name__":"_v939_source_provenance_helpers","__file__":str(helper_path)}
    exec(compile(code,str(helper_path),"exec",dont_inherit=True),helper)
    drift=json.loads(drift_raw)["changed_originals"]
    assert len(drift)==19
    evidence=open_verified_sources(drift,helper)
    new, changes=rebind(json.loads(draft_raw),evidence["source_objects"],drift)
    draft_ref=save("UNAPPROVED_MANAGER_BASE_CURRENT_WINDOWS.json",new)
    assert draft_ref["bytes"]<=131072
    evidence.update(schema="g2-v939-current-system-source-provenance/1",
                    state="CHANGED_WINDOWS_ORIGINALS_VERIFIED_AND_NATIVE_DRAFT_REBOUND",
                    basis={"V938_difference":drift_ref,"prior_native_draft":prior_ref,"ordinary_helper":helper_ref},
                    native_unapproved_draft=draft_ref,native_changes=changes,
                    native_body_and_EOF_request_delta=sum(row["current"]["bytes"]-row["old"]["bytes"] for row in changes),
                    native_full_runtime_window_pass=False,R56_apphelp_source_ready_for_candidate_pin=True,
                    R56_current_candidate_changed=False,formal_native_starts=0,formal_R56_starts=0,protected_writes=0)
    result=save("current_windows_provenance.actual.json",evidence)
    print(json.dumps({"state":evidence["state"],"catalog_signatures":len(drift),"native_rebound":len(changes),
                      "native_body_delta":evidence["native_body_and_EOF_request_delta"],"report":result},ensure_ascii=False))


if __name__=="__main__":
    main()
