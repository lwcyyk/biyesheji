"""Stage the observer-to-issuer grant and the pre-ACK authority handoff."""

import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OBSERVER = BASE/"G2_V654_NATIVE_POSITIVE_CLOCK_SAME_BUILD_V1"/"CANDIDATE"/"g2_native_live_observer_v654.py"
DRIVER = BASE/"G2_V671_NATIVE_FRESH_AUTHORITY_SAME_BUILD_V1"/"observer_driver.positive_v671.py"
MANAGER = BASE/"G2_V678_NATIVE_PROTECTED_CONSOLE_REBIND_V1"/"management_host.positive_candidate_v678.py"
PINNED = {
    OBSERVER:"760a3c3daf40d960eec293882100bd2c7fd37507eb1fdeca417b5deee1aaaa15",
    DRIVER:"5914c76015390508d26307827c8484561f89ca6169cf9510e4080e5703969d93",
    MANAGER:"5a8a914a8e3365012c4513c4feb4da9be817a25703d4eb139f03efeb61b2138d",
}

BIND_CONTRACT=r'''def require_commit_witness_contract(contract, authority_birth):
    reference = contract.get("commit_witness")
    require(type(reference) is dict and set(reference) == {"authority_pid", "authority_created", "endpoint"}
            and type(reference["authority_pid"]) is int and reference["authority_pid"] > 0
            and reference["authority_pid"] == authority_birth["pid"]
            and reference["authority_created"] == str(authority_birth["created"]),
            "COMMIT_WITNESS_CONTRACT_AUTHORITY")
    prefix = r"\\.\pipe\g2-native-commit-v684-"
    endpoint = reference["endpoint"]
    require(type(endpoint) is str and endpoint.startswith(prefix) and len(endpoint) == len(prefix) + 32
            and all(c in "0123456789abcdef" for c in endpoint[len(prefix):]),
            "COMMIT_WITNESS_CONTRACT_ENDPOINT")
    return reference
'''


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def ref(path,body):
    return {"path":str(path),"bytes":len(body),"sha256":sha256(body).hexdigest()}


def edit(body,needle,replacement):
    require(body.count(needle)==1,"PINNED_STAGE_SITE:"+needle.splitlines()[0][:86])
    return body.replace(needle,replacement,1)


def stage_observer(body):
    body=edit(body,"ISSUER=CODE/'g2_native_source_issuer_v654.exe'","ISSUER=CODE/'g2_native_source_issuer_v684.exe'")
    body=edit(body,"class LiveIssuerObservation:",BIND_CONTRACT+"\n\nclass LiveIssuerObservation:")
    body=edit(body,"        self.process=self.thread=self.entry=self.observer_grant=None",
              "        self.process=self.thread=self.entry=self.observer_grant=None\n"
              "        self.witness_authority=self.witness_authority_birth=None")
    body=edit(body,"    def guard_contract(self):",'''    def bind_witness_authority(self, original, birth):
        require(self.witness_authority is None and not self.created and not original.closed
                and birth["exited"] == 0 and not birth["in_job"], "OBSERVER_WITNESS_AUTHORITY_ORIGINAL")
        self.witness_authority = original
        self.witness_authority_birth = birth.copy()

    def guard_contract(self):''')
    body=edit(body,"        self.pins.append((pin,actual))\n        self.api.budget.charge(\"issuer_clock_win32_load_resolve_query\"",
              "        self.pins.append((pin,actual))\n"
              "        require(self.witness_authority is not None, 'OBSERVER_WITNESS_ORIGINAL_REQUIRED')\n"
              "        require_commit_witness_contract(body, self.witness_authority_birth)\n"
              "        self.api.budget.charge(\"issuer_clock_win32_load_resolve_query\"")
    body=edit(body,
              "        self.observer_grant=self.sdk.OwnedHandle(self.api,duplicate.value,'observer_private_query_wait')\n"
              "        for child_reads",
              "        self.observer_grant=self.sdk.OwnedHandle(self.api,duplicate.value,'observer_private_query_wait')\n"
              "        witness_copy=wintypes.HANDLE()\n"
              "        self.api.budget.charge('witness_authority_original_query_wait_launch_grant')\n"
              "        self.api.win(self.api.DuplicateHandle(current.value,self.witness_authority.value,current.value,\n"
              "            ctypes.byref(witness_copy),QUERY_WAIT,True,0),'witness authority launch grant')\n"
              "        witness_grant=self.held.enter_context(self.sdk.OwnedHandle(\n"
              "            self.api,witness_copy.value,'issuer_witness_authority_launch_copy'))\n"
              "        for child_reads")
    body=edit(body,
              "            str(self.self_ref['created']),str(self.observer_grant.value),str(self.directory),self.contract_ref['sha256']),\n"
              "            [sin,sout,serr,self.observer_grant],sin,sout,serr,appcontainer=False)",
              "            str(self.self_ref['created']),str(self.observer_grant.value),str(self.directory),self.contract_ref['sha256'],\n"
              "            str(witness_grant.value)),\n"
              "            [sin,sout,serr,self.observer_grant,witness_grant],sin,sout,serr,appcontainer=False)")
    return edit(body,"for item in (sin,sout,serr,self.observer_grant):item.close()",
                "for item in (sin,sout,serr,self.observer_grant,witness_grant):item.close()")


def stage_driver(body,observer_sha):
    body=edit(body,PINNED[OBSERVER],observer_sha)
    body=edit(body,
        "    channel.verify_endpoint()\n"
        "    return ProtectedDocumentIntake(session, channel, formal['control_directory_reference'])",
        "    channel.verify_endpoint()\n"
        "    session.bind_witness_authority(original,birth)\n"
        "    return ProtectedDocumentIntake(session, channel, formal['control_directory_reference'])")
    return edit(body,"and native['post_commit_start_approved'] is True and native['closed'] is True,",
                "and native['post_commit_start_approved'] is True and native['closed'] is True\n"
                "            and native.get('commit_witness_write_issued') is True\n"
                "            and native.get('commit_witness_write_returned') is True\n"
                "            and native.get('commit_witness_written') == 211,")


def stage_manager(body,observer_sha,driver_sha):
    body=edit(body,PINNED[OBSERVER],observer_sha)
    body=edit(body,PINNED[DRIVER],driver_sha)
    body=edit(body,"ROLE_RUN='native-formal-positive-v678'","ROLE_RUN='native-formal-positive-v687'")
    body=edit(body,"def configure_positive_manager(protected_plan):",
              BIND_CONTRACT+"\n\n"+'''def register_issuer_witness(registrar, authority_original, authority_control, issuer_original, birth, formal, contract):
    witness = require_commit_witness_contract(contract, formal['authority_birth'])
    deadline = api.budget.work_until_ns
    require(sdk.moment_ns() < deadline, 'AUTHORITY_ISSUER_WITNESS_REGISTRATION_DEADLINE')
    receipt = registrar(authority_original=authority_original, authority_control=authority_control,
                        issuer_original=issuer_original, issuer_birth=birth.copy(),
                        endpoint=witness["endpoint"], deadline_ns=deadline)
    require(receipt == {"state":"AUTHORITY_ISSUER_WITNESS_ORIGINAL_BOUND",
                        "authority_birth":formal['authority_birth'],"issuer_birth":birth,
                        "endpoint":witness["endpoint"]}, 'AUTHORITY_ISSUER_WITNESS_REGISTRATION_UNKNOWN')
    require(sdk.moment_ns() < deadline, 'AUTHORITY_ISSUER_WITNESS_REGISTRATION_DEADLINE')
    verify_original_authority(authority_original,authority_control,formal['authority_birth'])


def configure_positive_manager(protected_plan):''')
    body=edit(body,"    configured=sdk.Win32(sdk.new_budget(selected,role='manager'))",
              "    require_commit_witness_contract(contract,formal['authority_birth'])\n"
              "    configured=sdk.Win32(sdk.new_budget(selected,role='manager'))")
    body=edit(body,"def run_positive_manager(protected_plan,authority_original,authority_pipe,authority_registrar):",
              "def run_positive_manager(protected_plan,authority_original,authority_pipe,authority_registrar,issuer_witness_registrar):")
    body=edit(body,"    require(callable(authority_registrar),'POSITIVE_MANAGER_AUTHORITY_REGISTRAR_REQUIRED')",
              "    require(callable(authority_registrar) and callable(issuer_witness_registrar),\n"
              "            'POSITIVE_MANAGER_BOTH_AUTHORITY_REGISTRARS_REQUIRED')")
    body=edit(body,"issuer_birth['image']==str(CODE/'g2_native_source_issuer_v654.exe')",
              "issuer_birth['image']==str(CODE/'g2_native_source_issuer_v684.exe')")
    return edit(body,"        result['issuer_birth']=issuer_birth;result['entry_birth']=entry_birth\n"
                "        owned_tree_adopted=True",
                "        result['issuer_birth']=issuer_birth;result['entry_birth']=entry_birth\n"
                "        owned_tree_adopted=True\n"
                "        result['issuer_witness_registration']='UNKNOWN'\n"
                "        register_issuer_witness(issuer_witness_registrar,authority_original,authority_pipe,\n"
                "                                issuer,issuer_birth,formal,plan['issuer_formal_contract'])\n"
                "        result['issuer_witness_registration']='AUTHORITY_ISSUER_WITNESS_ORIGINAL_BOUND'")


def function_source(body,name):
    return ast.get_source_segment(body,next(n for n in ast.walk(ast.parse(body))
                                           if isinstance(n,ast.FunctionDef) and n.name==name))


def checks(observer,driver,manager):
    assert function_source(observer,'require_commit_witness_contract')==function_source(manager,'require_commit_witness_contract')
    launch=function_source(observer,'start_birth')
    assert launch.index('issuer_work_ns=self.guard_contract()')<launch.index("'witness_authority_original_query_wait_launch_grant'")
    assert launch.index('witness_grant=self.held.enter_context')<launch.index('self.api.create_process(ISSUER')
    assert 'str(witness_grant.value))' in launch and '[sin,sout,serr,self.observer_grant,witness_grant]' in launch
    assert launch.index('self.observer_grant,witness_grant):item.close()')<launch.index('self.api.ResumeThread(self.thread.value)')
    assert function_source(driver,'positive_authority_intake').index('channel.verify_endpoint()')<function_source(
        driver,'positive_authority_intake').index('session.bind_witness_authority(original,birth)')
    action=function_source(manager,'run_positive_manager')
    assert action.index("issuer=duplicate_query(p,offer['issuer_original']")<action.index('register_issuer_witness(issuer_witness_registrar')
    assert action.index('register_issuer_witness(issuer_witness_registrar')<action.index("api.write(ack_writer,b'A')")
    continuation=function_source(driver,'continue_positive')
    assert continuation.index('session.commit(plan_ref, commit_ref)')<continuation.index('documents.start_decision(observed, deadline)')
    observed=function_source(driver,'positive_observer_terminal')
    assert "native.get('commit_witness_write_issued') is True" in observed and "native.get('commit_witness_written') == 211" in observed
    authority={"pid":70,"created":1230}
    issuer={"pid":90,"created":1300}
    record={"authority_pid":70,"authority_created":"1230","endpoint":r"\\.\pipe\g2-native-commit-v684-"+"f"*32}
    contract={"commit_witness":record}
    env={"require":require,"api":SimpleNamespace(budget=SimpleNamespace(work_until_ns=100)),
         "sdk":SimpleNamespace(moment_ns=lambda:30),"verify_original_authority":lambda *args:None}
    exec(BIND_CONTRACT+"\n"+function_source(manager,'register_issuer_witness'),env)
    assert env['require_commit_witness_contract'](contract,authority)==record
    good={"state":"AUTHORITY_ISSUER_WITNESS_ORIGINAL_BOUND","authority_birth":authority,
          "issuer_birth":issuer,"endpoint":record["endpoint"]}
    def expect(receipt,expected):
        try:
            env['register_issuer_witness'](lambda **kwargs:receipt,object(),object(),object(),issuer,
                                           {"authority_birth":authority},contract)
        except ValueError as error:
            assert str(error)==expected
        else:
            assert expected is None
    expect(good,None)
    expect(good|{"issuer_birth":issuer|{"created":1301}},"AUTHORITY_ISSUER_WITNESS_REGISTRATION_UNKNOWN")
    expect(good|{"endpoint":record["endpoint"][:-1]+"0"},"AUTHORITY_ISSUER_WITNESS_REGISTRATION_UNKNOWN")
    return {"same_contract_actions":True,"no_copy_before_contract":True,"new_literal_argv_and_five_handles":True,
            "copy_closed_before_issuer_resume":True,"driver_first_verifies_original_channel":True,
            "original_issuer_registered_before_ACK":True,"terminal_requires_successful_witness_write":True,
            "wrong_issuer_birth_and_wrong_endpoint_refused":True}


def save(path,body):
    with path.open("xb") as out:
        if out.write(body)!=len(body):
            raise OSError("STAGED_SHORT_WRITE:"+path.name)


def main():
    data={p:p.read_bytes() for p in PINNED}
    for p,pin in PINNED.items():
        require(ref(p,data[p])["sha256"]==pin,"PINNED_STAGE_INPUT:"+p.name)
    o=stage_observer(data[OBSERVER].decode())
    d=stage_driver(data[DRIVER].decode(),sha256(o.encode()).hexdigest())
    m=stage_manager(data[MANAGER].decode(),sha256(o.encode()).hexdigest(),sha256(d.encode()).hexdigest())
    outputs={HERE/"g2_native_live_observer_v687.py":o,HERE/"observer_driver.positive_v687.py":d,
             HERE/"management_host.positive_candidate_v687.py":m}
    for path,text in outputs.items():
        compile(text,str(path),"exec")
    result=checks(o,d,m)
    for path,text in outputs.items():
        save(path,text.encode())
    receipt={"state":"WITNESS_ABI_AND_PRE_ACK_BINDING_STAGED_STATIC",
             "inputs":[ref(path,content) for path,content in data.items()],
             "outputs":[ref(path,text.encode()) for path,text in outputs.items()],
             "controls":result,"formal_dispatch_allowed":False,"protected_publications":0,
             "formal_native_starts":0,"formal_native_remaining":1,
             "pending":["same-build Entry/ROOT/S issuer paths and custody-bound digests",
                        "concrete independent issuer registrar on its granted channel",
                        "additional witness server and actual document provider, formal unified resources"]}
    save(HERE/"candidate_build.actual.json",(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n").encode())
    print(json.dumps({"state":receipt["state"],"checks":len(result),"formal_native_remaining":1}))


if __name__=="__main__":
    main()
