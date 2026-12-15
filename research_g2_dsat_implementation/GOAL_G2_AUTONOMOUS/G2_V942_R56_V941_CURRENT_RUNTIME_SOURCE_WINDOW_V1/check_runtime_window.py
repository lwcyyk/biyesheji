"""Read the closed V941 publication and current R56 runtime originals together."""

from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
SITE=BASE/"G2_V941_R56_CURRENT_APPHELP_PUBLICATION_V1"
CODE=Path(r"D:\G2-CC02-FormalHostCode-V1")
OLD,NEW=CODE/"G2_R56_DIRECT_SOURCE_V903",CODE/"G2_R56_DIRECT_SOURCE_V941"


def pin(path, expected):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==expected,path
    return raw,{"path":str(path),"bytes":len(raw),"sha256":expected}


def part(path, expected):
    raw,ref=pin(path,expected)
    return json.loads(raw),ref


def use(path,checksum,tag):
    raw,ref=pin(path,checksum)
    module={"__name__":tag,"__file__":str(path)}
    exec(compile(raw,str(path),"exec",dont_inherit=True),module)
    return module,ref


def main():
    terminal,tr=part(SITE/"launch.actual.json","8869ad55044f7c3241f0f3b216412ce36a4be82019e8ed8d6e637d90597f283e")
    publication,pr=part(SITE/"publication.actual.json","581fbe166a130c96b277e7ae08c5ef64af0761c128af8be3655adcbaa3824f40")
    observed,rb=part(SITE/"independent_readback.actual.json","530a9784806b03dc5a34594c85f7ade0cef6453cd629c9039271969c1deddf03")
    catalogue,old=part(BASE/"G2_V909_R56_V903_RUNTIME_CATALOGUE_V1/runtime_catalogue.unapproved.json",
                        "ea266d21bac5040f05a798d923844a8d9da4b8bc4fceb22d88310404dccc641b")
    windows,wr=part(BASE/"G2_V939_CURRENT_WINDOWS_SOURCE_PROVENANCE_V1/current_windows_provenance.actual.json",
                     "040ba50b8a519b9c796437022059a1e3cf56f2a5847de68846fb88e8a3b0aa3a")
    drift,dr=part(BASE/"G2_V938_REBOOT_RUNTIME_SOURCE_DRIFT_V1/runtime_source_drift.actual.json",
                   "63652b772fbb205f38877a7ae3a95155d3f29b0b6c9ddcd216e8237c4a09c967")
    assert terminal["exit_code"]==0 and terminal["original_handle_closed"] and terminal["original_identity_confirmed"]
    assert all(v["EOF"] for v in terminal["streams"].values()) and terminal["formal_starts"]==0
    assert publication["state"]=="PREPARED_READONLY_RUNTIME_TREE" and terminal["publication"]["sha256"]==pr["sha256"]
    assert observed["state"]=="PASS_SCOPED_ORDINARY_PHYSICAL_READBACK" and observed["publication_digest"]==pr["sha256"]
    files={Path(row["path"]).name:row for row in observed["objects"]["files"]}
    assert len(files)==22 and not catalogue["formal_loader_enabled"]
    changed={row["path"].casefold():row for row in windows["source_objects"] if "R56" in row["dispositions"]}
    baseline={row["path"].casefold():row["baselines"]["R56"] for row in drift["changed_originals"]
              if "R56" in row["baselines"]}
    assert len(changed)==12 and changed.keys()==baseline.keys()
    code_translation={}
    rows={}
    source_changes=[]
    for row in catalogue["source_rows"]:
        path=Path(row["path"])
        canonical=row["path"].casefold()
        if path.parent==OLD:
            entry=files[path.name]
            assert Path(entry["path"]).parent==NEW and entry["protected"] and entry["EOF"]
            assert entry["identity"]!=row["identity"]
            code_translation[canonical]=entry["path"]
            current={**entry,"links":1}
        elif canonical in changed:
            previous=baseline[canonical]
            assert all(previous[k]==row[k] for k in ("identity","bytes","sha256","links"))
            qualified=changed[canonical]
            assert qualified["signature"]["status"]=="Valid" and qualified["signature"]["type"]=="Catalog"
            current={**row,**{field:qualified[field] for field in
                       ("identity","bytes","sha256","links","descriptor_sha256","owner","ordinary_maximum")}}
        else:
            current=row
        if current is not row:
            source_changes.append({"path":current["path"],"previous":{k:row[k] for k in ("identity","bytes","sha256")},
                                   "current":{k:current[k] for k in ("identity","bytes","sha256")}})
        rows[current["path"].casefold()]=current
    assert len(code_translation)==22 and len(source_changes)==34
    assert len(rows)==len({row["identity"] for row in rows.values()})==106
    helper,helper_ref=use(BASE/"G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py",
                          "21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7","_v942_source_readonly")
    reader,reader_ref=use(BASE/"G2_V909_R56_V903_RUNTIME_CATALOGUE_V1/rebind_runtime.py",
                          "dc83fdbdc1de3597a0bf154eb48a0f6b0529893048c950f1a7a78c1e42e258ca","_v942_file_window")
    reader["NEW"]=NEW
    support,sdk,api=helper["api_for_reading"]()
    provenance={"publication_terminal":tr,"publication":pr,"independent_readback":rb,"old_catalogue":old,
                "windows_provenance":wr,"windows_difference":dr,"ordinary_source_guard":reader_ref,"ordinary_helper":helper_ref}
    report={"schema":"g2-v942-r56-v941-runtime-source-window/1","basis":provenance,"formal_R56_starts":0,
            "formal_loader_enabled":False,"formal_R2_credit":0,"protected_writes":0,"publication_verified":True}
    try:
        actor,held,linked,exception,requests,meter=reader["window"](api,sdk,helper,support,rows,observed["objects"]["directory"])
        assert requests==sum(row["bytes"]+1 for row in rows.values())
        assert exception["identity"]==changed[str(Path(exception["path"])).casefold()]["identity"]
        t01=[rows[path.casefold()] for path in catalogue["existing_T01_rows"]]
        assert len(t01)==6 and all(row["EOF"] for row in t01)
        def rebind(path):
            return code_translation.get(path.casefold(),path)
        shared=[rebind(path) for path in catalogue["proposed_shared_image_rows"]]
        assert len(shared)==17 and all(path.casefold() in rows for path in shared)
        report.update(state="PASS_V941_CURRENT_ORDINARY_RUNTIME_SOURCES",actor=actor,source_rows=held,source_changes=source_changes,
                      source_file_count=len(held),changed_windows_source_count=len(changed),published_files_rebound=len(files),
                      current_T01_originals=t01,two_link_originals=linked,exact_apphelp_source=exception,
                      proposed_shared_image_rows=shared,
                      proposed_role_source_lists={role:[rebind(path) for path in paths]
                                                  for role,paths in catalogue["proposed_role_source_lists"].items()},
                      selected_read_meter=meter,body_and_EOF_read_requests=requests,
                      scope="Observed file custody only. Per-role membership remains projected until actual same-W loading.")
    except (ValueError,OSError,AssertionError,sdk.HostRefusal) as failure:
        report.update(state="UNKNOWN_SOURCE_WINDOW_NO_RETRY",issue={"type":type(failure).__name__,"message":str(failure)[:240]},
                      selected_read_meter=api.budget.snapshot())
    with (HERE/"runtime_catalogue.actual.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(report,out,indent=2,ensure_ascii=False)
        out.write("\n")
    print(json.dumps({key:report[key] for key in ("state","source_file_count","body_and_EOF_read_requests","issue","selected_read_meter")
                      if key in report}))
    return 0 if report["state"].startswith("PASS_") else 2


if __name__=="__main__":
    raise SystemExit(main())
