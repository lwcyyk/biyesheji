"""Freeze a Job-free two-registration preflight from the proved components."""

import ast
from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V686=BASE/"G2_V686_JOB_FREE_AUTHORITY_BRIDGE_DESCRIPTOR_FIX_V1"/"probe.py"
V689=BASE/"G2_V689_NATIVE_ISSUER_WITNESS_REGISTRATION_V1"/"probe.py"
REGISTRAR=V689.with_name("authority_witness_registration_v689.py")
OLD_CONTROL_SHA="b2f623a2f83655ac87e17ab4b9885043a53fd400566bf686d7ea18f7288edb9a"
OLD_JOB_SHA="48be684527c173d712dd1fdb0452fc45126b4ff5a7d7553fd36b120ede981b7d"
REGISTRAR_SHA="607f37d706b9d766dab37f835cf599cbee392b41e9e96a94dbf991d23bfadedf"
CONSOLE_PID=31048
CONSOLE_CREATED="134410971836257375"


def exact(path,digest):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError("PREFLIGHT_PREDECESSOR_CHANGED:"+path.name)
    return raw


def function(text,name):
    return ast.get_source_segment(text,next(n for n in ast.parse(text).body
        if isinstance(n,ast.FunctionDef) and n.name==name))


def assign(text,name):
    node=next(n for n in ast.parse(text).body if isinstance(n,ast.Assign)
              and any(isinstance(k,ast.Name) and k.id==name for k in n.targets))
    return ast.get_source_segment(text,node),ast.literal_eval(node.value)


def edit(body,old,new):
    if body.count(old)!=1:
        raise ValueError("PREFLIGHT_CHANGE_SITE:"+old.splitlines()[0])
    return body.replace(old,new,1)


def stage(body,qualified):
    body=edit(body,"import json\n","import json\nimport os\nimport struct\n")
    body=edit(body,"PUBLIC_EVENT=", 'V647=BASE/"G2_V647_NATIVE_AUTHORITY_REFERENCE_SERVER_V1"/"authority_reference_server.py"\nPUBLIC_EVENT=')
    listen=function(qualified,"named_listen")
    listen=edit(listen,"name,connector,ordinary,inspect_descriptor):","name,name_allowed,ordinary,inspect_descriptor):")
    listen=edit(listen,'    connector.require(connector.LOCAL_ENDPOINT.fullmatch(name),"DIAGNOSTIC_LOCAL_LISTENER")',
                '    if not name_allowed(name):\n        raise ValueError("DIAGNOSTIC_LOCAL_LISTENER")')
    body=edit(body,function(body,"named_listen"),function(qualified,"listener_descriptor_reader")+"\n\n\n"+listen)
    body=edit(body,function(body,"byte_channel"),function(qualified,"byte_channel"))
    body=edit(body,function(body,"check_ordinary"),function(qualified,"check_diagnostic_admin"))
    body=body.replace("check_ordinary(","check_diagnostic_admin(")
    body=edit(body,'def act_authority(payload, sdk, rtl, channel_type, connector, helpers, witness_reader):',
                    'def act_authority(payload, sdk, rtl, channel_type, connector, helpers, witness_reader, reference_server):')
    begin='        require(payload["manager_birth"]["in_job"],"FIXTURE_MANAGER_JOB")\n'
    # Detect the exact inherited prelude, rather than silently replacing a
    # similarly named function in another role.
    p=body.index(begin)
    q=body.index("        helpers.emit_ready()",p)
    body=body[:p]+'''        require(not payload["manager_birth"]["in_job"],"DIAGNOSTIC_MANAGER_JOB")
        token=api.token(manager)
        require(token["user_sid"]==sdk.OWNER_SID and token["type"]==1 and token["elevated"]==1
                and not token["appcontainer"],"DIAGNOSTIC_MANAGER_TOKEN")
        inspect_descriptor=listener_descriptor_reader(api,require)
        with api.linked_ordinary_token() as ordinary:
            control,control_acl=named_listen(api,sdk,held,payload["control"],connector.LOCAL_ENDPOINT.fullmatch,
                                             ordinary,inspect_descriptor)
            data,data_acl=named_listen(api,sdk,held,payload["data"],connector.LOCAL_ENDPOINT.fullmatch,
                                       ordinary,inspect_descriptor)
            commit_pipe,witness_acl=named_listen(api,sdk,held,payload["witness"],rtl.valid_witness_endpoint,
                                                  ordinary,inspect_descriptor)
'''+body[q:]
    p=body.index("        try:\n            rtl.WitnessRegistrationServer(")
    q=body.index("        after_issuer_reg=api.budget.snapshot()",p)
    body=body[:p]+'''        registrar=rtl.WitnessRegistrationServer(reader,held,authority_birth,payload["data"],
                                                 Path(sys.executable),payload["witness"],Path(sys.executable))
        start=api.budget.snapshot()
        receipt=registrar.serve_observer(deadline)
        after_reg=api.budget.snapshot()
        second=registrar.serve_issuer(deadline)
'''+body[q:]
    body=edit(body,"witness_reader._CommitWitnessReader(witness_transport,",
              "witness_reader.IndependentCommitWitness(witness_transport,")
    body=edit(body,"""        peer=connector.verify_original_peer(api,data,observer,observer_birth,server_end=True)
        pipe_reader=byte_channel(channel_type,sdk,api,connector,data,observer,observer_birth)
        require(pipe_reader.read_exact(1,deadline)==b"R","FIXTURE_DATA_REQUEST")""",
        '''        pipe_reader=byte_channel(channel_type,sdk,api,connector,data,observer,observer_birth)
        peer_check=reference_server.AuthorityReferenceServer(pipe_reader,None,HERE,issuer_birth={},entry_birth={})
        peer_check.verify_observer()
        peer=observer_birth
        pipe_reader.polls_left=pipe_reader.maximum_polls
        pipe_reader.bytes_left=1
        require(pipe_reader.read_exact(1,deadline)==b"R","FIXTURE_DATA_REQUEST")''')
    body=edit(body,'                      "formal_job_gate_rejected":True,"data_eof":True,',
        '                      "job_free_registrars_commit_reader_and_V647_passed":True,"data_eof":True,\n'
        '                      "listening_pipe_acl":[control_acl,data_acl,witness_acl],')
    for variable,label in (("frame","FIXTURE_WITNESS_DATA_ACK"),("frame","FIXTURE_DATA_ACK")):
        needle=f'        require({variable}.read_exact(1,deadline)==b"K","{label}")'
        if label=="FIXTURE_WITNESS_DATA_ACK":
            needle=needle.replace('        require(', '        rtl.require(')
        body=edit(body,needle,f'        {variable}.polls_left={variable}.maximum_polls\n'
                              f'        {variable}.bytes_left=1\n'+needle)
    body=edit(body,'                and auth["all_closed"] and auth["formal_job_gate_rejected"] and api.budget.live_handles==0',
              '                and auth["all_closed"] and auth["job_free_registrars_commit_reader_and_V647_passed"]\n'
              '                and api.budget.live_handles==0')
    body=edit(body,'    command=[sys.executable,"-I","-S","-B","-X","utf8",str(Path(__file__)),module_hash]',
        '    command=[sys.executable,"-I","-S","-B","-X","utf8","-c",FROZEN_LOADER,str(Path(__file__)),\n'
        '             str(FROZEN_BYTES),FROZEN_SHA,module_hash]')
    loader_source,loader=assign(qualified,"FROZEN_LOADER")
    body=edit(body,'def main():',loader_source+'\n\n\n'+function(qualified,"verify_console")+'\n\n\ndef main():')
    # The console verifier uses os.getppid(); keep standard imports identical
    # to the V686 version even if the ordinary fixture omitted them.
    for name in ("os","struct"):
        if f"import {name}\n" not in body:
            body=edit(body,'import sys\n',f'import {name}\nimport sys\n')
    body=edit(body,'    parser.add_argument("--role",nargs=2)\n    args=parser.parse_args()',
        '    parser.add_argument("--role",nargs=2)\n'
        '    parser.add_argument("--console-pid",type=int)\n'
        '    parser.add_argument("--console-created",type=int)\n'
        '    args=parser.parse_args()\n'
        '    if type(globals().get("FROZEN_BYTES")) is not int or len(globals().get("FROZEN_SHA",""))!=64:\n'
        '        raise ValueError("DIAGNOSTIC_PINNED_BOOTSTRAP_REQUIRED")')
    body=edit(body,'    rtl=load(HERE/"authority_witness_registration_v689.py",args.module_hash,"_v689_registrar")',
              '    rtl=load(HERE.parent/"G2_V689_NATIVE_ISSUER_WITNESS_REGISTRATION_V1"/'
              '"authority_witness_registration_v689.py",args.module_hash,"_v690_registrar")')
    body=edit(body,'    channel=sources.AuthorityReferenceChannel',
              '    reference=load(BASE/"G2_V647_NATIVE_AUTHORITY_REFERENCE_SERVER_V1"/"authority_reference_server.py",\n'
              '                   "9b5ef02e88d92c6109369405d3a9719fe510f15c509603826134a8740fa3eb6e","_v690_v647")\n'
              '    channel=sources.AuthorityReferenceChannel')
    body=edit(body,'act_authority(payload,sdk,rtl,channel,connector,helpers,witness_reader)',
              'act_authority(payload,sdk,rtl,channel,connector,helpers,witness_reader,reference)')
    body=edit(body,'    save("probe.intent.json",{"registrar_sha256":args.module_hash,"ordinary_children_max":3,"formal_native_starts":0})',
              '    rtl.require(args.console_pid==31048 and args.console_created==134410971836257375,\n'
              '                "V690_BOUND_CONSOLE_REQUIRED")\n'
              '    bound=verify_console(sdk,rtl,args.console_pid,args.console_created)\n'
              '    save("probe.intent.json",{"registrar_sha256":args.module_hash,"diagnostic_children_max":3,\n'
              '                              "console":bound["console"],"probe_sha256":FROZEN_SHA,"formal_native_starts":0})')
    body=edit(body,'            "formal_native_starts":0,"formal_native_remaining":1}',
              '            "formal_native_starts":0,"formal_native_remaining":1,"origin":bound,"credentials_read":0}')
    assert body.count("TWO_REGISTRATIONS_ONE_CONTROL_AND_DIRECT_WITNESS_OBSERVED")==2
    success="PASS_JOB_FREE_TWO_REGISTRATIONS_WITNESS_PREFLIGHT_ONLY"
    body=body.replace("TWO_REGISTRATIONS_ONE_CONTROL_AND_DIRECT_WITNESS_OBSERVED",success)
    assert "._serve_once(" not in body and "._serve_issuer_once(" not in body
    assert "witness_reader.IndependentCommitWitness" in body and "peer_check.verify_observer()" in body
    assert "serve_next(" not in body and "LogonUser" not in body and "verify_console(sdk,rtl,args" in body
    compile(body,"v690_job_free_probe","exec")
    return body,loader,success


def save(path,data):
    with path.open("xb") as stream:
        assert stream.write(data)==len(data)


def main():
    qualified=exact(V686,OLD_CONTROL_SHA).decode()
    ordinary=exact(V689,OLD_JOB_SHA).decode()
    exact(REGISTRAR,REGISTRAR_SHA)
    body,loader,success=stage(ordinary,qualified)
    data=body.encode()
    digest=sha256(data).hexdigest()
    stub=HERE/"probe.py"
    command=(
        "if ($PID -ne 31048 -or $PSVersionTable.PSEdition -ne 'Desktop' -or -not "
        "[Environment]::Is64BitProcess) { throw 'V690_EXISTING_ADMIN_WINDOWS_POWERSHELL_REQUIRED' }; "
        "$g2Console=[Diagnostics.Process]::GetCurrentProcess(); "
        "try {$g2Born=$g2Console.StartTime.ToFileTimeUtc().ToString()} finally {$g2Console.Dispose()}; "
        "if ($g2Born -cne '134410971836257375') {throw 'V690_CONSOLE_INSTANCE'}; "
        "& 'C:\\Program Files\\Python314\\python.exe' -I -S -B -u -X utf8 -c "
        +'"'+loader+'" '+f"'{stub}' {len(data)} '{digest}' '{REGISTRAR_SHA}' --console-pid $PID --console-created $g2Born; "
        +'"V690 preflight exit=$LASTEXITCODE"')
    fence=chr(96)*3
    markdown=("# V690 Job 外三端点诊断\n\n"
              "在 PID 31048 的原管理员 Windows PowerShell 粘贴整行执行一次，回传末两行或原样报错。\n\n"
              +fence+"powershell\n"+command+"\n"+fence+"\n")
    proof={"state":"FROZEN_JOB_FREE_TWO_REGISTRATION_WITNESS_PREFLIGHT",
           "source":{"path":str(stub),"bytes":len(data),"sha256":digest},
           "registrar":{"path":str(REGISTRAR),"sha256":REGISTRAR_SHA},
           "console":{"pid":CONSOLE_PID,"created":CONSOLE_CREATED},
           "expected_pass":success,"maximum_attempts":1,"diagnostic_children_max":3,
           "formal_native_starts":0,"formal_native_remaining":1,"site_command":command}
    save(stub,data)
    save(HERE/"SITE_COMMAND.md",markdown.encode())
    save(HERE/"package.frozen.json",(json.dumps(proof,ensure_ascii=False,indent=2)+"\n").encode())
    print(json.dumps(proof,ensure_ascii=False))


if __name__=="__main__":
    main()
