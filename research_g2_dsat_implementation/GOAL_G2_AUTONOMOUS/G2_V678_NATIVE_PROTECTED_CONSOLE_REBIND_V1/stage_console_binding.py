"""Bind the Native manager's console to an approved physical plan record."""

import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"G2_V671_NATIVE_FRESH_AUTHORITY_SAME_BUILD_V1"/"management_host.positive_candidate_v671.py"
PIN="5619380f5e982b25271e663770989ec8d527bbfbe982e0a02f27d26bad69493b"
CONSOLE_IMAGE=Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")


CHECKS=r'''def validate_admin_console(reference):
    image = Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
    require(type(reference) is dict and set(reference) == {"pid", "created", "image"}
            and type(reference["pid"]) is int and 0 < reference["pid"] < 2**32
            and type(reference["created"]) is str and 1 <= len(reference["created"]) <= 20
            and reference["created"].isascii() and reference["created"].isdecimal()
            and 0 < int(reference["created"]) < 2**64
            and str(int(reference["created"])) == reference["created"]
            and type(reference["image"]) is str and Path(reference["image"]) == image,
            "MANAGEMENT_PROTECTED_CONSOLE_REFERENCE")
    return reference


def verify_admin_console(held, reference):
    expected = validate_admin_console(reference)
    pid = expected["pid"]
    require(os.getppid() == pid, "MANAGEMENT_EXISTING_CONSOLE_PARENT")
    api.budget.charge("OpenProcess_existing_console")
    console = held.enter_context(sdk.OwnedHandle(api, api.OpenProcess(0x101000, False, pid), "existing_console"))
    api.budget.charge("GetProcessId_existing_console", read=4)
    require(api.GetProcessId(console.value) == pid, "MANAGEMENT_CONSOLE_ORIGINAL_PID")
    actual = api.fingerprint(console, expected_pid=pid)
    require(str(actual["created"]) == expected["created"] and not actual["exited"] and not actual["in_job"]
            and Path(actual["image"]) == Path(expected["image"]), "MANAGEMENT_CONSOLE_IDENTITY")
    token = api.token(console)
    require(token["user_sid"] == sdk.OWNER_SID and token["type"] == 1 and token["elevated"] == 1
            and not token["appcontainer"], "MANAGEMENT_CONSOLE_PRIMARY_ADMIN")
    return actual'''


def one(source, old, new):
    if source.count(old)!=1:
        raise ValueError("FROZEN_CHANGE_SITE:"+old.splitlines()[0])
    return source.replace(old,new,1)


def stage(source):
    source=one(source,"ROLE_RUN='native-formal-positive-v671'","ROLE_RUN='native-formal-positive-v678'")
    source=one(source,"\ndef configure_positive_manager(protected_plan):",
               "\n"+CHECKS+"\n\n\ndef configure_positive_manager(protected_plan):")
    source=one(source,"    resources=candidate.get('formal_approved_resources')",
               "    validate_admin_console(candidate.get('admin_console'))\n"
               "    resources=candidate.get('formal_approved_resources')")
    start="        require(os.getppid()==30756,'MANAGEMENT_EXISTING_CONSOLE_PARENT')\n"
    end="        ordinary=held.enter_context(api.linked_ordinary_token())\n"
    head,marker,tail=source.partition(start)
    old_section,boundary,after=tail.partition(end)
    assert marker and boundary and '134406621264898708' in old_section
    source=head+"        result['manager_console']=verify_admin_console(held,plan['admin_console'])\n"+boundary+after
    compile(source,"management_host.positive_candidate_v678.py","exec")
    return source


def require(test,reason):
    if not test:
        raise ValueError(reason)


def reject(callback,reason):
    try:
        callback()
    except ValueError as error:
        require(str(error)==reason,"WRONG_CONSOLE_REFUSAL:"+str(error))
    else:
        raise ValueError("CONSOLE_CONTROL_ACCEPTED:"+reason)


def exercise(source):
    module=ast.parse(source)
    checks=[n for n in module.body if isinstance(n,ast.FunctionDef)
            and n.name in ("validate_admin_console","verify_admin_console")]
    opened=[]
    admitted={"pid":5311,"created":"134411000000000000","image":str(CONSOLE_IMAGE)}
    live={"pid":5311,"created":int(admitted["created"]),"image":str(CONSOLE_IMAGE),"exited":0,"in_job":False}
    token={"user_sid":"OWNED_FIXTURE","type":1,"elevated":1,"appcontainer":False}
    parent=SimpleNamespace(pid=admitted["pid"])
    holder=SimpleNamespace(value=19)
    api=SimpleNamespace(
        budget=SimpleNamespace(charge=lambda *args,**kwargs:None),
        OpenProcess=lambda rights,inherit,pid: opened.append((rights,inherit,pid)) or holder.value,
        GetProcessId=lambda handle:live["pid"],
        fingerprint=lambda handle,expected_pid:live.copy(),
        token=lambda handle:token.copy())
    sdk=SimpleNamespace(OwnedHandle=lambda api,value,name:holder,OWNER_SID=token["user_sid"])
    held=SimpleNamespace(enter_context=lambda handle:handle)
    env={"Path":Path,"require":require,"api":api,"sdk":sdk,"os":SimpleNamespace(getppid=lambda:parent.pid)}
    exec(compile(ast.Module(body=checks,type_ignores=[]),"<v678-console-checks>","exec"),env)
    verify=env["verify_admin_console"]
    require(verify(held,admitted)==live and opened==[(0x101000,False,admitted["pid"])],
            "CONSOLE_POSITIVE_AND_MINIMAL_OPEN")
    parent.pid+=1
    reject(lambda:verify(held,admitted),"MANAGEMENT_EXISTING_CONSOLE_PARENT")
    require(len(opened)==1,"WRONG_PARENT_OPENED")
    parent.pid=admitted["pid"]
    live["created"]+=1
    reject(lambda:verify(held,admitted),"MANAGEMENT_CONSOLE_IDENTITY")
    live["created"]-=1
    live["in_job"]=True
    reject(lambda:verify(held,admitted),"MANAGEMENT_CONSOLE_IDENTITY")
    live["in_job"]=False
    token["elevated"]=0
    reject(lambda:verify(held,admitted),"MANAGEMENT_CONSOLE_PRIMARY_ADMIN")
    reject(lambda:verify(held,admitted|{"image":r"C:\Windows\System32\cmd.exe"}),
           "MANAGEMENT_PROTECTED_CONSOLE_REFERENCE")
    reject(lambda:verify(held,admitted|{"created":int(admitted["created"])}),"MANAGEMENT_PROTECTED_CONSOLE_REFERENCE")
    assert "30756" not in source and "134406621264898708" not in source
    require(source.index("verify_admin_console(held,plan['admin_console'])")<source.index("api.create_directory(DIRECTORY"),
            "CONSOLE_CHECK_AFTER_PREPARATION")
    return {"new_console_body_shape_only":True,"wrong_parent_refused_before_open":True,"pid_reuse_refused":True,
            "job_refused":True,"non_admin_refused":True,"wrong_image_refused":True,
            "nondecimal_creation_refused":True,"gate_before_protected_preparation":True}


def main():
    old=OLD.read_bytes()
    assert sha256(old).hexdigest()==PIN
    candidate=stage(old.decode())
    result=exercise(candidate)
    body=candidate.encode()
    path=HERE/"management_host.positive_candidate_v678.py"
    with path.open("xb") as stream:
        assert stream.write(body)==len(body)
    proof={"state":"PROTECTED_PLAN_CONSOLE_REBIND_STAGED_STATIC_ONLY",
           "predecessor":{"path":str(OLD),"sha256":PIN,"bytes":len(old)},
           "candidate":{"path":str(path),"sha256":sha256(body).hexdigest(),"bytes":len(body)},
           "controls":result,"record_schema":{"pid":"positive Win32 process ID","created":"decimal FILETIME string",
                "image":str(CONSOLE_IMAGE)},"actual_binding_required":"V677 or equivalent qualified site receipt",
           "formal_native_starts":0,"formal_native_remaining":1,"formal_dispatch_allowed":False}
    with (HERE/"candidate_build.actual.json").open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(proof,stream,ensure_ascii=False,indent=2)
        stream.write("\n")
    print(json.dumps({"state":proof["state"],"checks":len(result),"formal_native_remaining":1}))


if __name__=="__main__":
    main()
