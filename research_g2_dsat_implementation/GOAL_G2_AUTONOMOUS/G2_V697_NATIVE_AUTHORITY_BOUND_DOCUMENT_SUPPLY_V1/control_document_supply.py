"""Model the authority's document originals without issuing any decision files."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE=Path(__file__).resolve().parent
V647=HERE.parent/"G2_V647_NATIVE_AUTHORITY_REFERENCE_SERVER_V1"/"authority_reference_server.py"
ROOT=Path("PUBLIC_DOCUMENT_CONTROL")
MANIFEST="manifest.json"
BIRTH="issuer_birth_receipt.json"
PLAN="execution_plan.json"
COMMIT="issuer_commit.json"
DECISION="independent_start_approval.json"


def need(ok,issue):
    if not ok:
        raise ValueError(issue)


def pack(doc):
    return json.dumps(doc,separators=(",",":"),sort_keys=True).encode()


def reference(leaf,serial,body):
    return {"path":str(ROOT/leaf),"identity":f"{serial:048x}","bytes":len(body),"sha256":sha256(body).hexdigest()}


class MemoryPin:
    def __init__(self,path,facts,body,opened):
        self.path=path
        self.facts=facts
        self.body=body
        self.offset=0
        self.opened=opened

    def __enter__(self):
        self.opened.append(self.path.name)
        return self

    def __exit__(self,*unused):
        self.opened.remove(self.path.name)


class ModelDisk:
    def __init__(self,entries,directory):
        self.entries=entries
        self.directory=directory
        self.reads=[]
        self.live=[]

    def open(self,path,access,*,directory=False,share):
        if directory:
            need(path==ROOT,"TEST_DIRECTORY")
            return MemoryPin(path,self.directory,b"",self.live)
        entry,data=self.entries[path.name]
        return MemoryPin(path,entry,data,self.live)

    def identity(self,handle,path,**unused):
        need(path==handle.path,"TEST_PIN_PATH")
        return handle.facts.copy()

    def descriptor(self,handle):
        return {"raw":b"MODEL_ACL","protected":True,"owner":"S-1-5-32-544","sha256":"a"*64}

    def allowed_mask(self,raw,ordinary):
        return 0

    def read(self,handle,maximum):
        self.reads.append((handle.path.name,maximum))
        start=handle.offset
        out=handle.body[start:start+maximum]
        handle.offset+=len(out)
        return out

    def source_end_identity(self,handle,actual):
        need(handle.facts==actual,"TEST_ORIGINAL_END")


def control(records,server,mode):
    born={"issuer":{"pid":40,"created":100},"entry":{"pid":41,"created":101},"observer":{"pid":39,"created":99}}
    identity_str={k:{"pid":v["pid"],"created":str(v["created"])} for k,v in born.items()}
    actor_fields={field:value for actor,birth in identity_str.items() for field,value in
                  ((actor+"_pid",birth["pid"]),(actor+"_created",birth["created"]))}
    bodies={}
    refs={}
    def add(leaf,body):
        bodies[leaf]=pack(body)
        refs[leaf]=reference(leaf,len(refs)+1,bodies[leaf])

    add(MANIFEST,{"schema":"g2-supervised-native-attempt/1","approved":True,"runs":1,"automatic_reruns":0,
                  "control_root":str(ROOT),"entry_authority":identity_str["entry"],
                  "source_issuer_instance":identity_str["issuer"]})
    add(BIRTH,{"schema":"g2-independent-issuer-birth/1","manifest_sha256":refs[MANIFEST]["sha256"],**actor_fields})
    add(PLAN,{"schema":"g2-qualified-formal-execution-plan/1","approved":True,"genuine_Grant_issued":True,
              "runs":1,"automatic_reruns":0,"entry_authority":identity_str["entry"],
              "qualification":{k:True for k in records["QUALIFICATION_FIELDS"]},
              "manifest":refs[MANIFEST],"independent_issuer_birth_receipt":refs[BIRTH]})
    add(COMMIT,{"schema":"g2-live-issuer-commit/1","state":"COMMITTED","plan_sha256":refs[PLAN]["sha256"],**actor_fields})
    event={"event":"COMMIT_OBSERVED","commit_sha256":refs[COMMIT]["sha256"],"challenge":"c"*64,"entry_resumes":0}
    decision_body={"schema":"g2-live-issuer-independent-start/1","decision":"APPROVE",
                   "post_commit_challenge":event["challenge"],"commit_sha256":event["commit_sha256"],**actor_fields}
    add(DECISION,decision_body)

    entries={leaf:(refs[leaf],contents) for leaf,contents in bodies.items()}
    if mode=="changed_decision_bytes":
        entries[DECISION]=(refs[DECISION],pack(decision_body|{"post_commit_challenge":"d"*64}))
    if mode=="wrong_file_id":
        entries[DECISION]=(refs[DECISION]|{"identity":"f"*48},bodies[DECISION])
    directory={"path":str(ROOT),"identity":"a"*48,"descriptor_sha256":"a"*64,"ordinary_maximum":0}
    disk=ModelDisk(entries,directory)
    offers=[]
    witness_reads=[]
    def offer(leaf,deadline):
        offers.append(leaf)
        return refs[leaf].copy()
    def witness_for_commit(ref,deadline):
        need(ref==refs[COMMIT],"TEST_WITNESS_COMMIT_JOIN")
        def observed(limit):
            witness_reads.append(limit)
            return event if mode!="wrong_witness" else event|{"commit_sha256":"e"*64}
        return SimpleNamespace(observed_commit=observed)

    outcome=None
    approval_messages=0
    with ExitStack() as held:
        context=SimpleNamespace(api=disk,sdk=SimpleNamespace(moment_ns=lambda:10),ordinary=object(),held=held,
                                pins=[],namespace_pins=[],directory=ROOT,approval_until_ns=80)
        supplied=records["IndependentDocumentRecords"](context,directory,offer,witness_for_commit,
                                                        born["issuer"],born["entry"],born["observer"])
        service=server["AuthorityReferenceServer"](None,supplied,ROOT,born["issuer"],born["entry"])
        try:
            if mode=="early":
                supplied.start_decision(event,58)
            else:
                service.manifest_response({"issuer":born["issuer"],"entry":born["entry"]},50)
                service.commit_response({"manifest":refs[MANIFEST],"birth_receipt":refs[BIRTH]},54)
                request=event if mode!="observer_echo_changed" else event|{"challenge":"b"*64}
                reply,_=service.start_response({"observed_commit":request},58)
                need(reply=={"approval":refs[DECISION],"body":decision_body},"TEST_REFERENCED_ORIGINAL")
                approval_messages+=1
        except ValueError as error:
            outcome=str(error)
        expected={
            "valid":None,
            "early":"AUTHORITY_RECORD_ORDER",
            "changed_decision_bytes":"DOCUMENT_INTAKE_FILE_BYTES:"+DECISION,
            "wrong_file_id":"DOCUMENT_INTAKE_FILE_ORIGINAL:"+DECISION,
            "wrong_witness":"AUTHORITY_RECORD_NATIVE_WITNESS_JOIN",
            "observer_echo_changed":"REFERENCE_SERVER_INDEPENDENT_COMMIT_REQUIRED",
        }[mode]
        need(outcome==expected and approval_messages==int(mode=="valid"),"CONTROL_OUTCOME:"+mode)
        if mode in ("early","wrong_witness","observer_echo_changed"):
            need(DECISION not in offers,"DECISION_OFFER_BEFORE_ACTUAL_WITNESS")
        if mode=="wrong_file_id":
            need(all(name!=DECISION for name,_ in disk.reads),"WRONG_DECISION_BODY_READ")
        if mode=="valid":
            need(len(disk.live)==6,"AUTHORITY_RECORD_ORIGINAL_PINS")
        live=len(disk.live)
    need(not disk.live,"TEST_ORIGINAL_TERMINAL_CLOSE")
    return {"case":mode,"issue":outcome,"offered_leaves":offers,"witness_reads":len(witness_reads),
            "approval_responses":approval_messages,"body_requested_bytes":sum(n for _,n in disk.reads),
            "originals_before_release":live,"originals_after_release":len(disk.live)}


def main():
    source=HERE/"authority_document_records_v697.py"
    prep=source.read_bytes()
    native=V647.read_bytes()
    need(sha256(native).hexdigest()=="9b5ef02e88d92c6109369405d3a9719fe510f15c509603826134a8740fa3eb6e",
         "V647_SOURCE_CHANGED")
    records,server={},{}
    exec(compile(prep,str(source),"exec"),records)
    exec(compile(native,str(V647),"exec"),server)
    results=[control(records,server,mode) for mode in
             ("valid","early","changed_decision_bytes","wrong_file_id","wrong_witness","observer_echo_changed")]
    result={"state":"ACTUAL_RECORD_BYTES_BEFORE_AUTHORITY_DELIVERY_MODEL_PASSED",
            "source_sha256":sha256(prep).hexdigest(),"modeled_cases":results,
            "actual_decision_files_created":0,"formal_native_starts":0,"formal_native_remaining":1}
    with (HERE/"document_supply_controls.actual.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(json.dumps({"state":result["state"],"cases":len(results)}))


if __name__=="__main__":
    main()
