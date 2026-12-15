"""Build a single-control-pipe fixture from the measured two-pipe test."""

from hashlib import sha256
from pathlib import Path
import ast


HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"G2_V676_NATIVE_REGISTRATION_TWO_PIPE_ACTUAL_V1"/"probe.py"
PIN="d3dcab14380d24504aaa8b2c98a279897596488a86b4327723462a8eb83fff8f"


def edit(body,old,new):
    if body.count(old)!=1:
        raise ValueError("PINNED_FIXTURE_SITE:"+old.splitlines()[0])
    return body.replace(old,new,1)


def main():
    raw=PREVIOUS.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError("V676_FIXTURE_SOURCE_CHANGED")
    body=raw.decode()
    body=edit(body, 'V673=BASE/"G2_V673_NATIVE_REGISTRATION_LIVE_IDENTITY_CONTROL_V1"/"probe.py"\n',
        'V673=BASE/"G2_V673_NATIVE_REGISTRATION_LIVE_IDENTITY_CONTROL_V1"/"probe.py"\n'
        'V681=BASE/"G2_V681_NATIVE_INDEPENDENT_COMMIT_WITNESS_V1"/"independent_commit_observation.py"\n'
        'PUBLIC_EVENT={"event":"COMMIT_OBSERVED","commit_sha256":"a"*64,"challenge":"b"*64,"entry_resumes":0}\n')
    body=edit(body,'def act_authority(payload, sdk, rtl, channel_type, connector, helpers):',
        'def act_authority(payload, sdk, rtl, channel_type, connector, helpers, witness_reader):')
    body=edit(body,
        '        data=named_listen(api,sdk,held,payload["data"],connector)\n        helpers.emit_ready()',
        '        data=named_listen(api,sdk,held,payload["data"],connector)\n'
        '        require(rtl.valid_witness_endpoint(payload["witness"]),"FIXTURE_WITNESS_LISTEN_SCOPE")\n'
        '        api.budget.charge("fixture_witness_listen")\n'
        '        value=api.CreateNamedPipeW(payload["witness"],3|0x80000,1|8,1,4096,4096,1000,None)\n'
        '        commit_pipe=held.enter_context(sdk.OwnedHandle(api,value,"fixture_commit_listener"))\n'
        '        helpers.emit_ready()')
    body=edit(body,
        '        registrar=rtl._RegistrationExchange(reader,held,authority_birth,payload["data"],Path(sys.executable))',
        '        registrar=rtl._WitnessRegistrationExchange(reader,held,authority_birth,payload["data"],Path(sys.executable),\n'
        '                                                     payload["witness"],Path(sys.executable))')
    body=edit(body,
        '            rtl.ObserverRegistrationServer(reader,held,authority_birth,payload["data"],Path(sys.executable))',
        '            rtl.WitnessRegistrationServer(reader,held,authority_birth,payload["data"],Path(sys.executable),\n'
        '                                          payload["witness"],Path(sys.executable))')
    body=edit(body,
        '        after_reg=api.budget.snapshot()\n        observer,observer_birth=registrar.original_for_reference_exchange()',
        '''        after_reg=api.budget.snapshot()
        second=registrar._serve_issuer_once(deadline,lambda birth: birth["in_job"])
        after_issuer_reg=api.budget.snapshot()
        issuer,issuer_birth=registrar.original_for_commit_witness()
        listen(api,sdk,commit_pipe,deadline,require)
        witness_transport=byte_channel(channel_type,sdk,api,connector,commit_pipe,issuer,issuer_birth)
        witness=witness_reader._CommitWitnessReader(witness_transport,PUBLIC_EVENT["commit_sha256"],
                                                     connector.verify_original_peer)
        require(witness.observed_commit(deadline)==PUBLIC_EVENT,"FIXTURE_ORIGINAL_ISSUER_COMMIT")
        api.write(commit_pipe,b"K")
        wait_eof(api,sdk,commit_pipe,deadline,require)
        require(api.wait(issuer,1000,tail=True),"FIXTURE_ISSUER_ORIGINAL_TERMINAL")
        issuer_terminal=api.terminal_fingerprint(issuer,issuer_birth)
        require(api.exit_code(issuer)==0 and issuer is registrar.issuer,"FIXTURE_ISSUER_ORIGINAL_EXIT")
        issuer.close(tail=True)
        commit_pipe.close(tail=True)
        observer,observer_birth=registrar.original_for_reference_exchange()''')
    body=edit(body,'                      "formal_job_gate_rejected":True,"data_eof":True,',
              '                      "formal_job_gate_rejected":True,"data_eof":True,\n'
              '                      "issuer_receipt":second,"same_issuer_original_terminal":issuer_terminal,\n'
              '                      "issuer_registration_meter":metered(after_reg,after_issuer_reg),"witness_eof":True,')
    body=edit(body,'def launch(helpers, command, role, args, parent_source, access):',
        '''def act_issuer(payload,sdk,rtl,channel_type,connector,helpers):
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    check_ordinary(api,sdk,rtl.require)
    with ExitStack() as held:
        authority=held.enter_context(sdk.OwnedHandle(api,payload["authority_handle"],"fixture_witness_authority"))
        helpers.emit_ready()
        rtl.require(sys.stdin.buffer.read(1)==b"X" and rtl.valid_witness_endpoint(payload["witness"]),
                    "ISSUER_FIXTURE_RELEASE")
        deadline=min(api.budget.work_until_ns,sdk.moment_ns()+8_000_000_000)
        api.budget.charge("fixture_issuer_witness_open_once")
        value=api.CreateFileW(payload["witness"],0xc0000000,0,None,3,0x00110000,None)
        pipe=held.enter_context(sdk.OwnedHandle(api,value,"fixture_issuer_opened_witness"))
        mode=wintypes.DWORD(1)
        api.budget.charge("fixture_issuer_witness_nowait")
        api.win(api.SetNamedPipeHandleState(pipe.value,ctypes.byref(mode),None,None),"fixture issuer nowait")
        frame=byte_channel(channel_type,sdk,api,connector,pipe,authority,payload["authority_birth"])
        frame.verify_endpoint()
        body=sdk.wire(PUBLIC_EVENT)
        api.write(pipe,body)
        rtl.require(frame.read_exact(1,deadline)==b"K","FIXTURE_WITNESS_DATA_ACK")
        frame.verify_endpoint()
        pipe.close(tail=True)
    rtl.require(not api.budget.live_handles and not api.budget.retained,"FIXTURE_WITNESS_CLOSE")
    print(json.dumps({"sent_bytes":len(body),"all_closed":True}),flush=True)


def launch(helpers, command, role, args, parent_source, access):''')
    body=edit(body,
        'def run(sdk, rtl, channel_type, connector, helpers, module_hash, phases):',
        'def run(sdk, rtl, channel_type, connector, helpers, witness_reader, module_hash, phases):')
    body=edit(body,
        '    command=[sys.executable,"-I","-S","-B","-X","utf8",str(Path(__file__)),module_hash]',
        '    witness_name=r"\\\\.\\pipe\\g2-native-commit-v684-"+uuid4().hex\n'
        '    command=[sys.executable,"-I","-S","-B","-X","utf8",str(Path(__file__)),module_hash]')
    body=edit(body,
        '{"manager_birth":owner,"control":control_name,"data":data_name}',
        '{"manager_birth":owner,"control":control_name,"data":data_name,"witness":witness_name}')
    body=edit(body,'callback=rtl.ObserverRegistrationClient(read)',
              'callback=rtl.AuthorityRegistrationClient(read)')
    body=edit(body,
        '            obs_stdout,obs_end=helpers.finish(rtl,api,observer,birth,idle=False)',
        '''            issuer=launch(helpers,command,"issuer",{"authority_birth":authority_birth,"witness":witness_name},
                          int(authority._handle),rtl.QUERY_WAIT)
            children.append(issuer)
            helpers.ready(rtl,issuer,"issuer_waiting_for_witness_registration",phases)
            issuer_birth=helpers.fingerprint(api,issuer)
            borrowed_issuer=SimpleNamespace(value=int(issuer._handle))
            before_issuer=api.budget.snapshot()
            second=callback.register_issuer(authority_original=original,authority_control=ctl,issuer_original=borrowed_issuer,
                                            issuer_birth=issuer_birth,endpoint=witness_name,deadline_ns=deadline)
            after_issuer=api.budget.snapshot()
            require(second=={"state":rtl.ISSUER_BOUND,"issuer_birth":issuer_birth,
                             "authority_birth":authority_birth,"endpoint":witness_name},"FIXTURE_ISSUER_WIRE_RECEIPT")
            phases.append({"state":"ISSUER_WITNESS_REGISTRATION_BEFORE_RELEASE","issuer_birth":issuer_birth})
            issuer_stdout,issuer_end=helpers.finish(rtl,api,issuer,issuer_birth,idle=False)
            issuer_payload=json.loads(issuer_stdout)
            require(issuer_payload=={"sent_bytes":len(sdk.wire(PUBLIC_EVENT)),"all_closed":True},
                    "FIXTURE_WITNESS_SENDER_RECEIPT")
            obs_stdout,obs_end=helpers.finish(rtl,api,observer,birth,idle=False)''')
    body=edit(body,
        '                and auth["all_closed"] and auth["formal_job_gate_rejected"] and api.budget.live_handles==0',
        '                and auth["all_closed"] and auth["formal_job_gate_rejected"] and api.budget.live_handles==0\n'
        '                and auth["issuer_receipt"]==second and auth["witness_eof"]\n'
        '                and auth["same_issuer_original_terminal"]["exited"]==issuer_end["exited"]')
    body=edit(body,
        '        for name,data in (("authority.payload.stdout.raw",auth_stdout),("observer.payload.stdout.raw",obs_stdout)):',
        '        for name,data in (("authority.payload.stdout.raw",auth_stdout),("observer.payload.stdout.raw",obs_stdout),\n'
        '                          ("issuer.payload.stdout.raw",issuer_stdout)):')
    body=edit(body,
        '                "authority_measurements":auth,"observer_measurements":obs,\n'
        '                "held_manager_originals_terminal":{"observer":obs_end,"authority":auth_end},"control_eof":True}',
        '                "authority_measurements":auth,"observer_measurements":obs,"issuer_receipt":second,\n'
        '                "manager_issuer_registration_meter":metered(before_issuer,after_issuer),\n'
        '                "held_manager_originals_terminal":{"observer":obs_end,"issuer":issuer_end,"authority":auth_end},"control_eof":True}')
    body=edit(body,
        '    rtl=load(HERE.parent/"G2_V674_NATIVE_REGISTRATION_TWO_PIPE_BRIDGE_V1"/"authority_observer_registration_v674.py",args.module_hash,"_v674_registered")',
        '    rtl=load(HERE/"authority_witness_registration_v689.py",args.module_hash,"_v689_registrar")\n'
        '    witness_reader=load(V681,"aad9ad2f544b1e73b164eebe6affcf84231acc88c0199bf2238081fa9b94edf1","_v689_witness")')
    body=edit(body,
        '            act_authority(payload,sdk,rtl,channel,connector,helpers)',
        '            act_authority(payload,sdk,rtl,channel,connector,helpers,witness_reader)')
    body=edit(body,
        '        else:\n            raise ValueError("FIXTURE_ROLE")',
        '        elif role == "issuer":\n            act_issuer(payload,sdk,rtl,channel,connector,helpers)\n'
        '        else:\n            raise ValueError("FIXTURE_ROLE")')
    body=edit(body,'"ordinary_children_max":2','"ordinary_children_max":3')
    body=edit(body,'run(sdk,rtl,channel,connector,helpers,args.module_hash,result["phases"])',
              'run(sdk,rtl,channel,connector,helpers,witness_reader,args.module_hash,result["phases"])')
    body=edit(body,'TWO_PIPE_REGISTRATION_AND_SAME_ORIGINAL_TERMINAL_OBSERVED',
              'TWO_REGISTRATIONS_ONE_CONTROL_AND_DIRECT_WITNESS_OBSERVED')
    body=edit(body,'return 0 if result["state"].startswith("TWO_PIPE") else 2',
              'return 0 if result["state"]=="TWO_REGISTRATIONS_ONE_CONTROL_AND_DIRECT_WITNESS_OBSERVED" else 2')
    body=edit(body,'zip(("authority","observer"),children,strict=False)',
              'zip(("authority","observer","issuer"),children,strict=False)')
    compile(body,"probe.py","exec")
    ast.parse(body)
    encoded=body.encode()
    with (HERE/"probe.py").open("xb") as stream:
        assert stream.write(encoded)==len(encoded)
    print(len(encoded),sha256(encoded).hexdigest())


if __name__=="__main__":
    main()
