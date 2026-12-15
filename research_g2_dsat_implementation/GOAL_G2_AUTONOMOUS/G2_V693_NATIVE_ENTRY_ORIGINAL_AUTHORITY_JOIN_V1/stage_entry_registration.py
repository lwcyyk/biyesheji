"""Include the original Entry in the post-observer registration."""

import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
REGISTRAR=BASE/"G2_V689_NATIVE_ISSUER_WITNESS_REGISTRATION_V1"/"authority_witness_registration_v689.py"
MANAGER=BASE/"G2_V688_NATIVE_WITNESS_SAME_BUILD_V1"/"management_host.positive_candidate_v688.py"
PINS={
    REGISTRAR:"607f37d706b9d766dab37f835cf599cbee392b41e9e96a94dbf991d23bfadedf",
    MANAGER:"fde6ef59222a0a0f3a01c7d474dcfe7bde82f0e5e7204415be0687353150dfed",
}


def require(ok,issue):
    if not ok:
        raise ValueError(issue)


def edit(body,left,right):
    require(body.count(left)==1,"ENTRY_ORIGINAL_PATCH_SITE:"+left.splitlines()[0])
    return body.replace(left,right,1)


def definition(body,name):
    tree=ast.parse(body)
    return ast.get_source_segment(body,next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name==name))


def registrar(source):
    source=edit(source,
        "    def register_issuer(self, *, authority_original, authority_control, issuer_original,\n"
        "                        issuer_birth, endpoint, deadline_ns):",
        "    def register_issuer(self, *, authority_original, authority_control, issuer_original,\n"
        "                        issuer_birth, entry_original, entry_birth, endpoint, deadline_ns):")
    source=edit(source,
        '        verify_original(channel.api, issuer_original, issuer_birth)\n'
        '        value = channel.exchange(ISSUER_ACTION, None,\n'
        '                                 {"endpoint": endpoint, "issuer_handle": issuer_original.value,\n'
        '                                  "issuer_birth": issuer_birth, "observer_birth": self.observer_birth}, deadline_ns)\n'
        '        require(value == {"state": ISSUER_BOUND, "issuer_birth": issuer_birth,\n'
        '                          "authority_birth": channel.birth, "endpoint": endpoint},',
        '        require(issuer_original.value != entry_original.value, "ENTRY_ORIGINAL_OFFER_ALIASED_HANDLE")\n'
        '        verify_original(channel.api, issuer_original, issuer_birth)\n'
        '        verify_original(channel.api, entry_original, entry_birth)\n'
        '        value = channel.exchange(ISSUER_ACTION, None,\n'
        '                                 {"endpoint": endpoint, "issuer_handle": issuer_original.value,\n'
        '                                  "issuer_birth": issuer_birth, "observer_birth": self.observer_birth,\n'
        '                                  "entry_handle": entry_original.value, "entry_birth": entry_birth}, deadline_ns)\n'
        '        require(value == {"state": ISSUER_BOUND, "issuer_birth": issuer_birth, "entry_birth": entry_birth,\n'
        '                          "authority_birth": channel.birth, "endpoint": endpoint},')
    assert source.count("def __init__(self, transport, held, authority_birth, endpoint, observer_image, witness_endpoint, issuer_image):")==2
    source=source.replace("def __init__(self, transport, held, authority_birth, endpoint, observer_image, witness_endpoint, issuer_image):",
                          "def __init__(self, transport, held, authority_birth, endpoint, observer_image,\n"
                          "                 witness_endpoint, issuer_image, entry_image):")
    source=edit(source,'        self.issuer = None\n        self.issuer_birth = None',
                '        self.issuer = None\n        self.issuer_birth = None\n'
                '        self.entry_image = Path(entry_image)\n        self.entry = None\n        self.entry_birth = None')
    source=edit(source,
        '        require(type(offer) is dict and set(offer) == {"endpoint", "issuer_handle", "issuer_birth", "observer_birth"}',
        '        require(type(offer) is dict and set(offer) == {"endpoint", "issuer_handle", "issuer_birth", "observer_birth",\n'
        '                                                       "entry_handle", "entry_birth"}\n'
        '                and offer["issuer_handle"] != offer["entry_handle"]')
    source=edit(source,
        '                "ISSUER_REGISTRATION_QUALIFIED_BIRTH")\n'
        '        transport.check_time(deadline)\n'
        '        self.verify_manager()\n'
        '        self.issuer = adopt_observer_original',
        '                "ISSUER_REGISTRATION_QUALIFIED_BIRTH")\n'
        '        entry_birth = offer["entry_birth"]\n'
        '        require(live_shape(entry_birth) and issuer_allowed(entry_birth) and Path(entry_birth["image"]) == self.entry_image\n'
        '                and entry_birth["created"] >= birth["created"]\n'
        '                and entry_birth["pid"] not in (birth["pid"], self.observer_birth["pid"],\n'
        '                                              transport.birth["pid"], self.authority_birth["pid"]),\n'
        '                "ENTRY_REGISTRATION_QUALIFIED_BIRTH")\n'
        '        transport.check_time(deadline)\n'
        '        self.verify_manager()\n'
        '        self.issuer = adopt_observer_original')
    source=edit(source,
        '        self.issuer_birth = birth.copy()\n'
        '        response = {"state": ISSUER_BOUND, "issuer_birth": birth,\n',
        '        self.issuer_birth = birth.copy()\n'
        '        self.entry = adopt_observer_original(transport.sdk, transport.api, self.held, transport.authority,\n'
        '                                             offer["entry_handle"], entry_birth)\n'
        '        self.entry_birth = entry_birth.copy()\n'
        '        response = {"state": ISSUER_BOUND, "issuer_birth": birth, "entry_birth": entry_birth,\n')
    source=edit(source,"    def original_for_commit_witness(self):",
        '''    def original_entry_for_reference_exchange(self):
        require(self.issuer_receipt_written and self.entry is not None, "ENTRY_REGISTRATION_REFERENCE_NOT_READY")
        birth = verify_original(self.transport.api, self.entry, self.entry_birth)
        return self.entry, birth

    def original_for_commit_witness(self):''')
    return edit(source,
        "        super().__init__(transport, held, authority_birth, endpoint, observer_image, witness_endpoint, issuer_image)",
        "        super().__init__(transport, held, authority_birth, endpoint, observer_image,\n"
        "                         witness_endpoint, issuer_image, entry_image)")


def manager(source):
    source=edit(source,"ROLE_RUN='native-formal-positive-v688'","ROLE_RUN='native-formal-positive-v693'")
    source=edit(source,"def register_issuer_witness(registrar, authority_original, authority_control, issuer_original, birth, formal, contract):",
        "def register_issuer_witness(registrar, authority_original, authority_control, issuer_original, birth,\n"
        "                            entry_original, entry_birth, formal, contract):")
    source=edit(source,
        '                        issuer_original=issuer_original, issuer_birth=birth.copy(),\n'
        '                        endpoint=witness["endpoint"], deadline_ns=deadline)',
        '                        issuer_original=issuer_original, issuer_birth=birth.copy(),\n'
        '                        entry_original=entry_original, entry_birth=entry_birth.copy(),\n'
        '                        endpoint=witness["endpoint"], deadline_ns=deadline)')
    source=edit(source,
        '                        "authority_birth":formal[\'authority_birth\'],"issuer_birth":birth,\n'
        '                        "endpoint":witness["endpoint"]},',
        '                        "authority_birth":formal[\'authority_birth\'],"issuer_birth":birth,"entry_birth":entry_birth,\n'
        '                        "endpoint":witness["endpoint"]},')
    return edit(source,
        "                                issuer,issuer_birth,formal,plan['issuer_formal_contract'])",
        "                                issuer,issuer_birth,entry,entry_birth,formal,plan['issuer_formal_contract'])")


def check_manager(source):
    bind=definition(source,"require_commit_witness_contract")
    register=definition(source,"register_issuer_witness")
    action=definition(source,"run_positive_manager")
    require(action.index("entry=duplicate_query(")<action.index("register_issuer_witness(issuer_witness_registrar")<
            action.index("api.write(ack_writer,b'A')"),"ENTRY_ORIGINAL_AND_ACK_ORDER")
    env={"require":require,"api":SimpleNamespace(budget=SimpleNamespace(work_until_ns=100)),
         "sdk":SimpleNamespace(moment_ns=lambda:50),"verify_original_authority":lambda *args:None}
    exec(bind+"\n"+register,env)
    auth={"pid":27,"created":200}
    issuer={"pid":41,"created":510}
    entry={"pid":42,"created":511}
    endpoint=r"\\.\pipe\g2-native-commit-v684-"+"a"*32
    contract={"commit_witness":{"authority_pid":27,"authority_created":"200","endpoint":endpoint}}
    genuine={"state":"AUTHORITY_ISSUER_WITNESS_ORIGINAL_BOUND","authority_birth":auth,
             "issuer_birth":issuer,"entry_birth":entry,"endpoint":endpoint}
    actor_origin,conn,issuer_origin,entry_origin=object(),object(),object(),object()
    def reply(offer):
        def create(**inputs):
            require(inputs["issuer_original"] is issuer_origin and inputs["entry_original"] is entry_origin
                    and inputs["entry_birth"]==entry,"ENTRY_ORIGINAL_NOT_PASSED")
            return offer
        env["register_issuer_witness"](create,actor_origin,conn,issuer_origin,issuer,entry_origin,entry,
                                       {"authority_birth":auth},contract)
    reply(genuine)
    for suspect in (genuine|{"entry_birth":entry|{"created":510}}, {k:v for k,v in genuine.items() if k!="entry_birth"}):
        try:
            reply(suspect)
        except ValueError as error:
            require(str(error)=="AUTHORITY_ISSUER_WITNESS_REGISTRATION_UNKNOWN","ENTRY_ACK_UNEXPECTED_REFUSAL")
        else:
            raise ValueError("ENTRY_ACK_WITHOUT_BOUND_ORIGINAL_ACCEPTED")


def main():
    bodies={path:path.read_bytes() for path in PINS}
    for path,body in bodies.items():
        require(sha256(body).hexdigest()==PINS[path], "PINNED_ENTRY_PREDECESSOR")
    r=registrar(bodies[REGISTRAR].decode())
    m=manager(bodies[MANAGER].decode())
    check_manager(m)
    out={HERE/"authority_witness_registration_v693.py":r.encode(),
         HERE/"management_host.positive_candidate_v693.py":m.encode()}
    for path,data in out.items():
        compile(data,str(path),"exec")
    for path,data in out.items():
        with path.open("xb") as handle:
            require(handle.write(data)==len(data),"ENTRY_CANDIDATE_SHORT_WRITE")
    result={"state":"ISSUER_AND_ENTRY_ORIGINALS_JOINED_BEFORE_MANAGER_ACK_STATIC",
            "inputs":[{"path":str(path),"bytes":len(body),"sha256":sha256(body).hexdigest()} for path,body in bodies.items()],
            "outputs":[{"path":str(path),"bytes":len(body),"sha256":sha256(body).hexdigest()} for path,body in out.items()],
            "manager_stale_or_missing_entry_receipt_refused":True,
            "formal_native_starts":0,"formal_native_remaining":1,"formal_dispatch_allowed":False}
    with (HERE/"candidate_build.actual.json").open("x",encoding="utf-8",newline="\n") as file:
        json.dump(result,file,ensure_ascii=False,indent=2)
        file.write("\n")
    print(result["state"])


if __name__=="__main__":
    main()
