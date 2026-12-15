"""Build one closed R56 source and preparation package from qualified current apphelp evidence."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import re
from types import SimpleNamespace


BASE=Path.cwd()
HERE=BASE/"G2_V941_R56_CURRENT_APPHELP_PUBLICATION_V1"
PRIOR=BASE/"G2_V935_R56_V912_CONSOLE_REBIND_V1"
CODE=Path(r"D:\G2-CC02-FormalHostCode-V1")
OLD="G2_R56_DIRECT_SOURCE_V912"
NEW="G2_R56_DIRECT_SOURCE_V941"
STAGED=HERE/"STAGED"
TARGET=CODE/NEW

PINS={
    "plan.json":"7005bb0ffe58dfdf8982add0c8298a005f1d48485874fa1071fa5f6f750b87bd",
    "publish.py":"1bef5d2f61946f4e97faca348ff57d4397e25736c899175c19d88abb5e2f7773",
    "launch_from_existing_console.py":"178ab5ee8b7ee5674d48d381d4fb6f8e7ef576c71aedbb3afc4e9c6061ac1e4d",
    "independent_readback.py":"5a0825cc3def9fd4db31283df6ef16f43446095d92e8f495a3d37faaf6ab2572",
    "check_preflight.py":"a6fe38b64315144c454728913fcd7240c16da700cb76d4fdbdc3870fb29b7d4c",
    "package_binding.json":"54896eecd2fc82e74c0c3b07e864f57a8adadb6dfa13cf5e27ad389a015bd376",
    "launch.actual.json":"9f97ebb5cbcf6eb1728c7e681b3825741738d47e2a4b0cb01f057399fda28896",
    "independent_readback.actual.json":"3de8867da29f0b006288ecf9fb43cd97226b2fe087694431cef9f22c50387715",
}
def digest(payload):
    return sha256(payload).hexdigest()
def ref(path,payload):
    return {"path":str(path),"bytes":len(payload),"sha256":digest(payload)}
def pin(path,checksum,size=None):
    with path.open("rb",buffering=0) as stream:
        payload=stream.read((size if size is not None else 262144)+1)
    assert sha256(payload).hexdigest()==checksum and (size is None or len(payload)==size),path
    return payload,ref(path,payload)
def encode(value):
    return (json.dumps(value,ensure_ascii=True,indent=2,sort_keys=True)+"\n").encode("ascii")
def create(path,payload):
    with path.open("xb") as out:
        assert out.write(payload)==len(payload)
    return ref(path,payload)
def replace(text,earlier,revised,expected=1):
    assert text.count(earlier)==expected,(earlier,text.count(earlier))
    return text.replace(earlier,revised)
def literal(source,name):
    node,=(node.value for node in ast.parse(source).body if isinstance(node,ast.Assign) and
           any(isinstance(key,ast.Name) and key.id==name for key in node.targets))
    return ast.literal_eval(node)
def assert_need(condition,issue):
    if not condition:
        raise ValueError(issue)
def check_gate(source,current,previous):
    tree=ast.parse(source)
    gate,=(node for node in ast.walk(tree) if isinstance(node,ast.FunctionDef) and node.name=="pin_source")
    ns={"_EXACT_TWO_LINK_IMAGE":current,"Path":Path,"need":assert_need}
    exec(compile(ast.Module(body=[gate],type_ignores=[]),"<local R56 pin control>","exec"),ns)
    def run(reference,links):
        pin_handle=SimpleNamespace(value=1)
        observed=current.copy()
        sdk=SimpleNamespace(hash_and_pin=lambda *_args,**_opts:(pin_handle,observed))
        file_meta=SimpleNamespace(_id_and_standard=lambda _:(
            current["identity"],current["bytes"],links,False,False))
        def reject_single_link(_):
            raise ValueError("SINGLE_LINK_REQUIRED")
        self=SimpleNamespace(api=SimpleNamespace(files=file_meta),sdk=sdk,pins=[],records=[],
                             protected=lambda *_a,**_kw:None,pin_single_link_source=reject_single_link)
        try:
            result=ns["pin_source"](self,reference)
        except ValueError as error:
            return str(error)
        assert result==current and self.records[0]["links"]==2
        return "CURRENT_EXACT_ORIGINAL_MODEL_PASS"
    models={"current":run(current,2),"previous":run(previous,2),"extra_link":run(current,3)}
    assert models=={"current":"CURRENT_EXACT_ORIGINAL_MODEL_PASS","previous":"SINGLE_LINK_REQUIRED","extra_link":"EXACT_IMAGE_LINK_SHAPE"}
    return models

def main():
    assert not TARGET.exists() and not STAGED.exists()
    prior={name:pin(PRIOR/name,checksum) for name,checksum in PINS.items()}
    _, terminal_ref=prior["launch.actual.json"]
    terminal=json.loads(prior["launch.actual.json"][0])
    published=json.loads(prior["independent_readback.actual.json"][0])
    assert terminal["exit_code"]==0 and terminal["original_handle_closed"] and all(
        value["EOF"] for value in terminal["streams"].values())
    assert published["state"]=="PASS_SCOPED_ORDINARY_PHYSICAL_READBACK" and published["publication_digest"]==terminal["publication"]["sha256"]
    originals={Path(row["path"]).name:row for row in published["objects"]["files"]}
    assert len(originals)==22
    windows_raw, windows_ref=pin(BASE/"G2_V939_CURRENT_WINDOWS_SOURCE_PROVENANCE_V1/current_windows_provenance.actual.json",
                                "040ba50b8a519b9c796437022059a1e3cf56f2a5847de68846fb88e8a3b0aa3a")
    windows=json.loads(windows_raw)
    apphelp,=(row for row in windows["source_objects"] if Path(row["path"]).name.casefold()=="apphelp.dll")
    assert apphelp["signature"]["status"]=="Valid" and apphelp["signature"]["os_binary"] and apphelp["links"]==2
    current={key:apphelp[key] for key in ("path","identity","bytes","sha256","links")}
    raw_sources={}
    for name,row in originals.items():
        path=Path(row["path"])
        assert path==CODE/OLD/name and row["EOF"] and row["protected"]
        raw_sources[name],_=pin(path,row["sha256"],row["bytes"])
    previous=literal(raw_sources["root_provider.py"],"_EXACT_TWO_LINK_IMAGE")
    assert previous["path"].casefold()==current["path"].casefold() and previous["sha256"]!=current["sha256"]
    revised={name:(payload.replace(OLD.encode(),NEW.encode()) if name.endswith(".py") else payload)
             for name,payload in raw_sources.items()}
    root=revised["root_provider.py"].decode()
    root,count=re.subn(r"^_EXACT_TWO_LINK_IMAGE = .+$",lambda _:"_EXACT_TWO_LINK_IMAGE = "+repr(current),root,flags=re.M)
    assert count==1 and literal(root,"_EXACT_TWO_LINK_IMAGE")==current
    revised["root_provider.py"]=root.encode()
    revised["trusted_h.py"]=replace(revised["trusted_h.py"].decode(),digest(raw_sources["targeted_validator.py"]),
                                   digest(revised["targeted_validator.py"])).encode()
    loader=revised["direct_loader.py"].decode()
    table={key:(name,len(revised[name]),digest(revised[name])) for key,(name,_,_) in literal(loader,"_SPECS").items()}
    loader,count=re.subn(r"^_SPECS = .+$",lambda _:"_SPECS = "+repr(table),loader,flags=re.M)
    assert count==1 and literal(loader,"_SPECS")==table
    assert not literal(loader,"_QUALIFIED_LOADER_READY") and Path(literal(loader,"_ROOT"))==TARGET
    revised["direct_loader.py"]=loader.encode()
    models=check_gate(root,current,previous)
    assert sum(map(len,revised.values()))==370391
    for name,payload in revised.items():
        if name.endswith(".py"):
            compile(payload,str(TARGET/name),"exec",dont_inherit=True)
            assert OLD.encode() not in payload
    STAGED.mkdir()
    source_rows=[]
    for name,payload in sorted(revised.items()):
        source_rows.append({**create(STAGED/name,payload),"future_path":str(TARGET/name),
                            "parent_sha256":originals[name]["sha256"]})
    candidate=create(HERE/"candidate_source_set.json",encode({
        "state":"CURRENT_APPHELP_PIN_REBOUND_CLOSED_LOADING","old_publication":terminal_ref,
        "old_readback":prior["independent_readback.actual.json"][1],"current_system_provenance":windows_ref,"files":source_rows,
        "pin_controls":models,"changed_files":[name for name in sorted(revised) if revised[name]!=raw_sources[name]],
        "formal_loader_enabled":False,"formal_R56_starts":0,"protected_writes":0}))
    plan=json.loads(prior["plan.json"][0])
    plan.update(source_root=str(STAGED),target_root=str(TARGET),directories=[str(TARGET)],
                previous_plan_sha256=PINS["plan.json"],source_candidate_manifest=candidate,
                source_files=[{"relative":Path(row["path"]).name,"source":row["path"],"target":row["future_path"],
                               "bytes":row["bytes"],"sha256":row["sha256"]} for row in source_rows])
    assert plan["formal_source_read_cap"] is None and plan["credential_reads"]==plan["formal_native_starts"]==0
    packed=encode(plan)
    assert len(packed)<=16384
    publisher=prior["publish.py"][0].decode().replace(OLD,NEW)
    publisher=replace(publisher,"PLAN_BYTES = 11136",f"PLAN_BYTES = {len(packed)}")
    publisher=replace(publisher,PINS["plan.json"],digest(packed))
    publisher=replace(publisher,"PUBLISHER_BYTES = 12061",f"PUBLISHER_BYTES = {len(publisher.encode())}")
    publish_raw=publisher.encode()
    assert literal(publisher,"PUBLISHER_BYTES")==len(publish_raw)
    launcher=prior["launch_from_existing_console.py"][0].decode().replace(OLD,NEW).replace("R56 V912 preparation","R56 V941 preparation").replace("V935_","V941_")
    start=launcher.index("    old_home = BASE / ")
    stop=launcher.index("    win = Win()",start)
    launcher=launcher[:start]+f"    exact(Path({terminal_ref['path']!r}), {terminal_ref['bytes']}, {terminal_ref['sha256']!r})\n"+launcher[stop:]
    launcher=replace(launcher,"b=f.read(12062)",f"b=f.read({len(publish_raw)+1})")
    launcher=replace(launcher,"12061",str(len(publish_raw)),2)
    launcher=replace(launcher,"11136",str(len(packed)))
    launcher=replace(launcher,PINS["plan.json"],digest(packed))
    launcher=replace(launcher,PINS["publish.py"],digest(publish_raw))
    readback=prior["independent_readback.py"][0].decode().replace(OLD,NEW).replace('"V912"','"V941"').replace("V935_","V941_")
    readback=replace(readback,PINS["plan.json"],digest(packed))
    readback=replace(readback,PINS["publish.py"],digest(publish_raw))
    checker=prior["check_preflight.py"][0].decode().replace("V912","V941").replace("V935","V941")
    arts={}
    for name,payload in {"plan.json":packed,"publish.py":publish_raw,"launch_from_existing_console.py":launcher.encode(),
                         "independent_readback.py":readback.encode(),"check_preflight.py":checker.encode()}.items():
        if name.endswith(".py"):
            compile(payload,str(HERE/name),"exec",dont_inherit=True)
        arts[name]=create(HERE/name,payload)
    wrapper=arts["launch_from_existing_console.py"]
    command=("if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne "
             "'134413599898703617') { throw 'V941_CONSOLE_INSTANCE_CHANGED' }; "
             "& 'C:\\Program Files\\Python314\\python.exe' -I -S -B -X utf8 -c "
             f"\"import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read({wrapper['bytes']+1});f.close();"
             f"assert len(b)=={wrapper['bytes']} and sha256(b).hexdigest()=='{wrapper['sha256']}';"
             "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})\" "
             f"'{wrapper['path']}'; \"R56 V941 publication exit=$LASTEXITCODE\"")
    arts["SITE_COMMAND.md"]=create(HERE/"SITE_COMMAND.md",("# V941 R56 单次准备发布\n\n"
        "在已绑定的 PID 14520 管理员窗口执行整行一次。\n\n```powershell\n"+command+"\n```\n").encode())
    binding=json.loads(prior["package_binding.json"][0])
    bound=wrapper["bytes"]+1+106329+len(publish_raw)+1+len(packed)+1+2*32769+262145+terminal_ref["bytes"]+1
    assert bound<binding["launcher_read_reserve_bytes"]
    binding.update(artifacts=arts,candidate=candidate,launcher_named_file_and_pipe_read_bound_bytes=bound,
                   publisher_effective_work_read_bytes=plan["preparation_limits"]["R2_work_read_bytes"]-524288-
                                                       (len(packed)+1+187149+len(publish_raw)+1+512),
                   prior_publication=terminal_ref,formal_role_starts=0)
    create(HERE/"package_binding.json",encode(binding))
    print(json.dumps({"state":"STAGED_CURRENT_APPHELP_PUBLICATION","target":str(TARGET),"launcher":wrapper},ensure_ascii=False))


if __name__=="__main__":
    main()
