"""Freeze one V753 protected source publication without dispatching it."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import types


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V620 = ROOT / "G2_V620_R56_V619_PUBLICATION_HANDOFF_V1"
V753 = ROOT / "G2_V753_R56_BOUND_RESOLVER_SUCCESSOR_BUILD_V1"
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V753")
PARENT_PID = 11848
PARENT_CREATED = "134411094075636605"
COUNT = 22
PAYLOAD = 366214


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pin(path, digest):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == digest, "V754_FROZEN_INPUT:" + path.name)
    return raw


def ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def emit(path, raw):
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "V754_STAGE_WRITE")
    return ref(path, raw)


def wire(value):
    return (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode("ascii")


def replace(text, before, after, count=1):
    need(text.count(before) == count, "V754_TEMPLATE_ANCHOR:" + before[:72])
    return text.replace(before, after)


def common(raw):
    return raw.decode("utf-8").replace("V620", "V754").replace("V619", "V753").replace("329871", str(PAYLOAD))


def make_publisher(old, plan, old_plan):
    text = common(old)
    text = replace(text, old_plan["sha256"], plan["sha256"])
    text = replace(text, f'PLAN_BYTES = {old_plan["bytes"]}', f'PLAN_BYTES = {plan["bytes"]}')
    for before, after in (('len(rows) != 16', 'len(rows) != 22'), ('plan["files"] != 16', 'plan["files"] != 22'),
                          ('len(result["files"]) == 16', 'len(result["files"]) == 22'), ('"files": 16, "directories": 1', '"files": 22, "directories": 1')):
        text = replace(text, before, after)
    text = replace(text, 'limits = sdk.default_limits()\n',
                   'limits = sdk.default_limits()\nlimits["R4"].update(files=22, directories=1)\n')
    text = replace(text, 'PUBLISHER_BYTES = 12015', 'PUBLISHER_BYTES = 00000')
    width = len(text.encode("utf-8"))
    need(10000 <= width <= 99999, "V754_PUBLISHER_WIDTH_FIELD")
    return replace(text, 'PUBLISHER_BYTES = 00000', f'PUBLISHER_BYTES = {width}').encode("utf-8")


def make_launcher(old, old_plan, old_pub, plan, publisher):
    text = common(old)
    for a,b in (("PARENT = 30756", f"PARENT = {PARENT_PID}"),("PARENT_BORN = 134406621264898708", f"PARENT_BORN = {PARENT_CREATED}"),
                (old_plan["sha256"],plan["sha256"]),(old_pub["sha256"],publisher["sha256"]),
                (f"b=f.read({old_pub['bytes']+1})",f"b=f.read({publisher['bytes']+1})"),
                (f"len(b)=={old_pub['bytes']}",f"len(b)=={publisher['bytes']}"),
                (f"exact(PUBLISHER, {old_pub['bytes']}, PUBLISHER_SHA)",f"exact(PUBLISHER, {publisher['bytes']}, PUBLISHER_SHA)"),
                (f"exact(PLAN, {old_plan['bytes']}, PLAN_SHA)",f"exact(PLAN, {plan['bytes']}, PLAN_SHA)"),
                ('len(actual["files"]) == 16','len(actual["files"]) == 22'),('plan["files"] != 16','plan["files"] != 22')):
        text = replace(text,a,b)
    return text.encode("utf-8")


def make_reader(old, old_plan, plan):
    text = common(old)
    text = replace(text,old_plan["sha256"],plan["sha256"])
    text = replace(text,'len(planned) != 16 or len(observed) != 16','len(planned) != 22 or len(observed) != 22')
    text = replace(text,'limits["R3"].update(handles=24, named_bytes=524288)',
                   'limits["R3"].update(handles=32, named_bytes=524288)')
    return text.encode("utf-8")


def preflight(files):
    path = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
    raw = pin(path,"bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")
    module=types.ModuleType("_v754_existing_preflight_helpers")
    module.__file__=str(path)
    exec(compile(raw,str(path),"exec"),module.__dict__)
    sdk,original_api=module.sdk_api()
    limits={**original_api.budget.limits, "R3":{**original_api.budget.limits["R3"], "handles":32}}
    api=sdk.Win32(sdk.new_budget(limits))
    with module.ordinary_actor(sdk,api) as (actor,token),ExitStack() as stack:
        parents=module.parents(api,stack,token)
        module.strict_absence(api,TARGET)
        held=[module.pin_source(api,stack,{"path":row["source"],"bytes":row["bytes"],"sha256":row["sha256"]}) for row in files]
        need(len({facts["identity"] for _,facts in held})==COUNT,"V754_SOURCE_ALIAS")
        for handle,facts in held:
            api.source_end_identity(handle,facts)
    need(api.budget.live_handles==0 and not api.budget.retained,"V754_ORDINARY_PREFLIGHT_CLOSE")
    return {"state":"PASS_V754_ORDINARY_PREPUBLICATION_SOURCE_AND_TARGET_ONLY", "actor":actor,
            "parents":[row[2] for row in parents],"source_identities":[facts for _,facts in held],
            "budget":api.budget.snapshot(),"protected_writes":0,"formal_starts":0}


def main():
    report = json.loads(pin(ROOT/"G2_V753_R56_BOUND_RESOLVER_SUCCESSOR_BUILD_ACTUAL_V1.json",
                            "8b185f8d38be613862b782c4ba29a7004c495fec2f6f12fb9ff09c89eb76d748"))
    candidate_ref = report["candidate_assets"]
    rows = json.loads(pin(Path(candidate_ref["path"]),candidate_ref["sha256"]))
    need(rows["state"]=="V753_BOUND_RESOLVER_STAGED_ONLY" and not rows["formal_loader_enabled"] and rows["formal_R56_starts"]==0,
         "V754_CANDIDATE_SCOPE")
    files=[]
    for entry in rows["files"]:
        source=Path(entry["path"])
        need(source.parent==V753/"STAGED" and Path(entry["future_path"])==TARGET/source.name,"V754_SOURCE_TARGET")
        files.append({"relative":source.name,"source":str(source),"target":str(TARGET/source.name),
                      "bytes":entry["bytes"],"sha256":entry["sha256"]})
    need(len(files)==len({f["relative"].casefold() for f in files})==COUNT and sum(f["bytes"] for f in files)==PAYLOAD,
         "V754_PAYLOAD_SCOPE")
    pinned_old = json.loads(pin(V620/"package.frozen.json", "d1c912c3f36914eb634d8b531dd44488478a1a97296791ba74d156ad7157ba26"))["artifacts"]
    original_plan=pinned_old["plan.json"]
    original_pub=pinned_old["publish.py"]
    plan=json.loads(pin(Path(original_plan["path"]), original_plan["sha256"]))
    plan.update(source_root=str(V753/"STAGED"),target_root=str(TARGET),directories=[str(TARGET)],source_files=files,
                files=COUNT,payload_bytes=PAYLOAD,previous_plan_sha256=original_plan["sha256"],
                source_candidate_manifest=candidate_ref,formal_source_read_cap=None,
                formal_native_starts=0,credential_reads=0,state="PENDING_ORIGINAL_ADMIN_CONSOLE")
    plan["preparation_limits"].update(R4_directories=1,R4_files=COUNT)
    plan_raw=wire(plan)
    need(len(plan_raw)<=16384,"V754_PLAN_READBACK_WIDTH")
    plan_ref=ref(HERE/"plan.json",plan_raw)
    pub=make_publisher(pin(Path(original_pub["path"]),original_pub["sha256"]),plan_ref,original_plan)
    pub_ref=ref(HERE/"publish.py",pub)
    launch_ref_old=pinned_old["launch_from_existing_console.py"]
    launch=make_launcher(pin(Path(launch_ref_old["path"]),launch_ref_old["sha256"]),original_plan,original_pub,plan_ref,pub_ref)
    launch_ref=ref(HERE/"launch_from_existing_console.py",launch)
    read_ref=pinned_old["independent_readback.py"]
    readback=make_reader(pin(Path(read_ref["path"]),read_ref["sha256"]),original_plan,plan_ref)
    for source in (pub,launch,readback): compile(source,"<V754 pinned template>","exec")
    old_site=pinned_old["SITE_COMMAND.md"]
    command=common(pin(Path(old_site["path"]),old_site["sha256"]))
    command=command.replace("30756",str(PARENT_PID)).replace(V620.name.replace("V620","V754").replace("V619","V753"),HERE.name)
    command=command.replace(str(launch_ref_old["bytes"]+1),str(launch_ref["bytes"]+1)).replace(str(launch_ref_old["bytes"]),str(launch_ref["bytes"]))
    command=replace(command,launch_ref_old["sha256"],launch_ref["sha256"])
    need(str(Path(launch_ref["path"])) in command and str(PARENT_PID) in command,"V754_SITE_BINDING")
    workspace={"plan.json":plan_raw,"publish.py":pub,"launch_from_existing_console.py":launch,
               "independent_readback.py":readback,"SITE_COMMAND.md":command.encode("utf-8")}
    package=HERE/"package.frozen.json"
    preflight_path=HERE/"ordinary_preflight.actual.json"
    need(not any((HERE/n).exists() for n in workspace) and not package.exists() and not preflight_path.exists(),"V754_ALREADY_STAGED")
    actual=preflight(files)
    observed=emit(preflight_path,wire(actual))
    built={key:emit(HERE/key,data) for key,data in workspace.items()}
    state={"schema":"g2-v754-r56-v753-protected-preparation/1","state":"FROZEN_AWAIT_ORIGINAL_ADMIN_CONSOLE",
           "source_candidate":candidate_ref,"previous_method":ref(V620/"package.frozen.json",(V620/"package.frozen.json").read_bytes()),
           "console":{"pid":PARENT_PID,"created":PARENT_CREATED},"artifacts":built,"ordinary_preflight":observed,
           "target_root":str(TARGET),"code_files":COUNT,"new_directories":1,"body_write_bytes":PAYLOAD,
           "readback_profile":"V753","readback_handle_cap":32,"publication_attempts_remaining":1,
           "protected_writes_observed":0,"formal_native_starts":0,"formal_native_remaining":1,"formal_R56":"NOT_RUN",
           "formal_loader_ready":False,"automatic_retries":0}
    emit(package,wire(state))
    print(json.dumps({"state":state["state"],"files":COUNT,"preparation_bytes":PAYLOAD,"preflight":actual["budget"]}))


if __name__ == "__main__":
    main()
