"""Bound the five current Native exchanges by taking the real frame paths in memory."""

import ast
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import runpy
import time
from types import SimpleNamespace as Box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
CONTROL = ROOT / "G2_NATIVE_FORMAL_ATTEMPT_999999"
PY314 = r"C:\Program Files\Python314\python.exe"
REG = r"\\.\pipe\g2-native-authority-v670-" + "1"*32
WIT = r"\\.\pipe\g2-native-commit-v684-" + "2"*32
U64, U32 = (1 << 64) - 1, (1 << 32) - 1
ROLES = ("authority", "observer", "issuer", "entry", "manager")
IMAGES = (PY314, PY314, str(CODE/"g2_native_source_issuer_v688.exe"),
          str(CODE/"g2_native_entry_authority_v688.exe"), PY314)
BIRTH = {k:{"pid":U32-i,"created":U64,"exited":0,"image":image,"in_job":False}
         for i,(k,image) in enumerate(zip(ROLES,IMAGES,strict=True))}
HANDLE = {k:U64-i for i,k in enumerate(ROLES)}
PROCS = {HANDLE[k]:BIRTH[k] for k in ROLES}
DIR = {"path":str(CONTROL),"identity":"0"*48,"descriptor_sha256":"0"*64,
       "ordinary_maximum":U32 & ~0xD0156}
OBSERVED = {"event":"COMMIT_OBSERVED","commit_sha256":"4"*64,"challenge":"6"*64,"entry_resumes":0}


def need(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def exact(path, digest):
    with path.open("rb",buffering=0) as source:
        raw=source.read(262145)
    need(len(raw)<=262144 and sha256(raw).hexdigest()==digest,"V767_PIN:"+path.name)
    return raw


def load_definitions(path,digest):
    exact(path,digest)
    return runpy.run_path(str(path))


def driver_client():
    path=CODE/"observer_driver.positive_v706.py"
    tree=ast.parse(exact(path,"8d70151d5df971f2c811ad9b0009aed9d617d4a793dcbf082ba26e9a05a9ba72"),filename=str(path))
    declaration=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="AuthorityReferenceChannel")
    def require(condition,issue):
        if not condition:
            raise ValueError(issue)
    scope={"__name__":"_v767_selected_observer_class","ctypes":ctypes,"wintypes":wintypes,
           "json":json,"time":time,"Path":Path,"require":require}
    exec(compile(ast.Module(body=[declaration],type_ignores=[]),str(path),"exec"),scope)
    return scope["AuthorityReferenceChannel"]


def file_ref(leaf,size,tag):
    return {"path":str(CONTROL/leaf),"identity":tag*48,"bytes":size,"sha256":tag*64}


MANIFEST=file_ref("manifest.json",32768,"1")
ISSUER_BIRTH=file_ref("issuer_birth_receipt.json",8192,"2")
PLAN=file_ref("execution_plan.json",32768,"3")
COMMIT=file_ref("issuer_commit.json",8192,"4")
APPROVAL=file_ref("independent_start_approval.json",8192,"5")


class PipePair:
    def __init__(self,sdk,client_type,peer,q,f):
        self.q,self.f=q,f
        self.requests,self.responses=[],[]
        self.from_client,self.from_server=b"",b""
        self.callback=None
        self.adoptions=[]
        self.documents=[]
        self.phase=None
        self.liveness_checks=0
        authority=Box(value=HANDLE["authority"])
        remote=Box(value=HANDLE[peer])
        budget=Box(charge=lambda *args,**kw:None)
        def get_pid(value):
            return PROCS[value]["pid"]
        def fingerprint(original,*,expected_pid):
            item=PROCS[original.value]
            need(item["pid"]==expected_pid,"V767_MODELED_ORIGINAL")
            return item.copy()
        shared={"GetProcessId":get_pid,"fingerprint":fingerprint,"budget":budget}
        incoming=Box(**shared,write=self.reply,GetCurrentProcess=lambda:HANDLE["authority"])
        outgoing=Box(**shared,write=self.request)
        self.server=Box(sdk=sdk,api=incoming,pipe=Box(value=7),authority=remote,birth=BIRTH[peer],maximum_polls=8,
                        maximum_request=q,maximum_response=f,check_time=lambda deadline:None,
                        read_exact=lambda width,deadline:self.read("from_client",width))
        self.client=client_type(sdk,outgoing,Box(value=7),authority,BIRTH["authority"],
                                maximum_request=q,maximum_response=f,maximum_polls=8,interval_ns=1)
        self.client.check_time=lambda deadline:None
        self.client.verify_endpoint=self.peer_check
        self.client.read_exact=lambda width,deadline:self.read("from_server",width)

    def peer_check(self):
        self.liveness_checks+=1

    def read(self,lane,width):
        value=getattr(self,lane)
        need(len(value)>=width,"V767_MISSING_WIRE_BYTES")
        setattr(self,lane,value[width:])
        return value[:width]

    def request(self,pipe,frame):
        need(not self.from_client and not self.from_server,"V767_REQUEST_ORDER")
        self.from_client=frame
        self.requests.append((self.phase,len(frame)))
        self.callback(1)
        need(not self.from_client,"V767_REQUEST_REMAINDER")

    def reply(self,pipe,frame):
        need(not self.from_server and int.from_bytes(frame[:4],"little")==len(frame)-4,"V767_RESPONSE_FRAME")
        self.responses.append((self.phase,len(frame)-4))
        self.from_server=frame


def join(sdk,reg,manager_type,observer_type,server_type,q,f):
    control=PipePair(sdk,manager_type,"manager",q,f)
    doc=PipePair(sdk,observer_type,"observer",q,f)
    def adopt(sdk,api,held,parent,value,birth):
        need(parent.value==HANDLE["manager"] and PROCS[value]==birth,"V767_MODELED_DUPLICATE_ORIGINAL")
        control.adoptions.append(birth["pid"])
        return Box(value=value)
    reg["WitnessRegistrationServer"].serve_observer.__globals__["adopt_observer_original"]=adopt
    possible=reg["WitnessRegistrationServer"](control.server,None,BIRTH["authority"],REG,PY314,
                                                   WIT,IMAGES[2],IMAGES[3])
    possible.verify_manager=control.peer_check
    registrar=reg["AuthorityRegistrationClient"](control.client)
    def selected(ref_name,value):
        doc.documents.append(ref_name)
        return value
    records=Box(manifest_ref=lambda deadline:selected("manifest",MANIFEST),
                commit_refs=lambda *args:selected("commit",(PLAN,COMMIT)),
                observed_commit=lambda deadline:selected("witness",OBSERVED.copy()),
                start_decision=lambda *args:selected("decision",(APPROVAL,{
                    "schema":"g2-live-issuer-independent-start/1","decision":"APPROVE",
                    "post_commit_challenge":OBSERVED["challenge"],"commit_sha256":COMMIT["sha256"]})))
    server=server_type(doc.server,records,CONTROL,BIRTH["issuer"],BIRTH["entry"])
    server.verify_observer=doc.peer_check
    doc.callback=server.serve_next
    stage="register_observer_original"
    try:
        control.phase,control.callback=stage,possible.serve_observer
        registrar(authority_original=control.client.authority,authority_control=control.client.pipe,
                  observer_original=Box(value=HANDLE["observer"]),observer_birth=BIRTH["observer"],
                  endpoint=REG,deadline_ns=1,directory_reference=DIR)
        stage="register_issuer_witness_original"
        control.phase,control.callback=stage,possible.serve_issuer
        registrar.register_issuer(authority_original=control.client.authority,authority_control=control.client.pipe,
            issuer_original=Box(value=HANDLE["issuer"]),issuer_birth=BIRTH["issuer"],
            entry_original=Box(value=HANDLE["entry"]),entry_birth=BIRTH["entry"],endpoint=WIT,deadline_ns=1)
        stage=doc.phase="manifest_ref"
        need(doc.client.manifest_ref(BIRTH["issuer"],BIRTH["entry"],1)==MANIFEST,"V767_MANIFEST_RESPONSE")
        stage=doc.phase="commit_refs"
        need(doc.client.commit_refs(MANIFEST,ISSUER_BIRTH,1)==(PLAN,COMMIT),"V767_COMMIT_RESPONSE")
        stage=doc.phase="start_decision"
        result=doc.client.start_decision(OBSERVED,1)
        need(result==(APPROVAL,{"schema":"g2-protected-start-reference/1","sha256":APPROVAL["sha256"]}),
             "V767_START_RESPONSE")
    except Exception as error:
        return {"state":"REFUSED","phase":stage,"issue":str(error),"requests":control.requests+doc.requests,
                "responses":control.responses+doc.responses,"modeled_adoptions":len(control.adoptions),
                "document_handlers":doc.documents}
    return {"state":"ALL_FIVE_EXCHANGES","requests":control.requests+doc.requests,
            "responses":control.responses+doc.responses,"modeled_adoptions":len(control.adoptions),
            "document_handlers":doc.documents,"client_pipe_empty":not (control.from_server or doc.from_server)}


def main():
    sdk,_=load_definitions(ROOT/"G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py",
                           "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")["sdk_api"]()
    route=json.loads(exact(ROOT/"G2_V755_PUBLICATION_READBACK_AND_PHYSICAL_ROUTE_V1/native_current_route.actual.json",
                           "83a58ab04fdd138eba057ea51641c292cb2695012f5b5290daca3542b3db2578"))["selected"]
    def role(name):
        row=route[name]
        return load_definitions(Path(row["path"]),row["sha256"])
    reg=role("AuthorityRegistration")
    manager=role("AuthorityReferenceChannel")["AuthorityReferenceChannel"]
    observer=driver_client()
    v762=json.loads(exact(ROOT/"G2_V762_NATIVE_START_REFERENCE_RESPONSE_ACTUAL_V1.json",
                          "456e4e267875bfe6781d99a87d1ef2e85fdba098694a2beb323be6dde066e87d"))
    successor=v762["new_sources"]["AuthorityReferenceServer"]
    server=load_definitions(Path(successor["path"]),successor["sha256"])["AuthorityReferenceServer"]
    config=(sdk,reg,manager,observer,server)
    allowed=join(*config,8192,8188)
    need(allowed["state"]=="ALL_FIVE_EXCHANGES" and allowed["client_pipe_empty"],"V767_MODEL_EXCHANGES")
    requests,responses=map(dict,(allowed["requests"],allowed["responses"]))
    q,f=max(requests.values()),max(responses.values())
    exact_caps=join(*config,q,f)
    need(exact_caps==allowed,"V767_COMPONENT_AT_COMMON_CEILINGS")
    old=join(*config,516,f)
    less_q=join(*config,q-1,f)
    less_f=join(*config,q,f-1)
    need((old["phase"],old["issue"])==("register_observer_original","AUTHORITY_REFERENCE_REQUEST_BOUND") and
         not old["requests"] and old["modeled_adoptions"]==0,"V767_HISTORICAL_CAP_CONTROL")
    need(less_q["issue"]=="AUTHORITY_REFERENCE_REQUEST_BOUND" and requests[less_q["phase"]]==q and
         less_q["phase"] not in dict(less_q["requests"]),"V767_ONE_SHORT_REQUEST")
    need(less_f["issue"]=="CC02_COMPLETE_SERIALIZED_CAPACITY" and responses[less_f["phase"]]==f and
         less_f["phase"] not in dict(less_f["responses"]),"V767_ONE_SHORT_RESPONSE")
    report={"state":"PASS_CURRENT_FIVE_FRAME_EXCHANGES_AND_EXACT_CAPACITY_BOUNDARIES",
            "case":{"directory":str(CONTROL),"abi_pid_bits":32,"abi_filetime_bits":64,"abi_handle_bits":64},
            "measured_frame_table":[{"phase":phase,"request_frame_bytes":width,"response_body_bytes":responses[phase],
                                     "response_frame_bytes":responses[phase]+4} for phase,width in requests.items()],
            "max_request_including_prefix":q,"max_response_body":f,"max_response_including_prefix":f+4,
            "sum_normal_request_frames":sum(requests.values()),"sum_normal_response_frames":sum(responses.values())+20,
            "failure_no_retry_controls":{"old_request_ceiling":old,"request_one_below":less_q,"response_one_below":less_f},
            "conditional_meter":{"five_request_cap_sum":5*q,"five_response_frame_cap_sum":5*(f+4),
                                 "authority_request_peek_bytes":"20*P; extra 4*P and at most 516 bytes for native witness",
                                 "authority_known_healthy_response_writes":5},
            "formal_native_starts":0,"actual_pipe_endpoints":0,"protected_writes":0,
            "scope":"Current owner serializers and both registration and document frame paths; process handles, pipes, "
                    "issuance, wall time, and peer observations are modeled. V762 server source is the frozen candidate."}
    with (HERE/"authority_frames.actual.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(report,out,indent=2)
        out.write("\n")
    print(report["state"])


if __name__=="__main__":
    main()
