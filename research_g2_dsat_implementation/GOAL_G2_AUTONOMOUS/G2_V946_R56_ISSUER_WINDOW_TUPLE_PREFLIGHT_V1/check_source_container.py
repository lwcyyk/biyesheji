"""Correct the collection shape and test the real issuer constructor with live originals."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
OLD=BASE/"G2_V945_R56_V941_CP314_OUTER_SAME_W_CHAIN_V1"


def pin(path, expected):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==expected,path
    return raw,{"path":str(path),"bytes":len(raw),"sha256":expected}


def save(name, raw):
    path=HERE/name
    with path.open("xb") as out:
        assert out.write(raw)==len(raw)
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode()


def main():
    prior, prior_ref=pin(OLD/"fixture.frozen.json","087e43e763dca3f870cee56a9ad33477e17f13dca847bd448d615505f85bc044")
    freeze=json.loads(prior)
    stop, stop_ref=pin(OLD/"fixture.stopped.actual.json","bef2a92f3b53bcae088cc48c8f9ffa692f2116cf579b46f7241402eef3d7e81f")
    assert json.loads(stop)["issue"]=="R56_ISSUER_SOURCE_WINDOW"
    trace, trace_ref=pin(OLD/"fixture.events.jsonl","0c9c7bcc887d7de49050bc6fe86c2a1d3d11d55c1c4b6f8d9f59c09084bd9ab6")
    events=[json.loads(line) for line in trace.splitlines()]
    spawned=[row["detail"] for row in events if row["phase"]=="ORDINARY_CREATE_RETURNED"]
    assert [row["role"] for row in spawned]==["ROOT","H","L","W"]
    actual_prefixes=[row["detail"]["role"] for row in events if row["phase"]=="ROLE_PREFIX_RECEIPT"]
    assert actual_prefixes==["ROOT","H","L"]
    deps_raw,_=pin(Path(freeze["dependencies"]["path"]),freeze["dependencies"]["sha256"])
    deps=json.loads(deps_raw)
    arts={}
    for name in ("W_entry.py","workload_payload.py"):
        row=freeze["sources"][name]
        raw,_=pin(Path(row["path"]),row["sha256"])
        arts[name]=save(name,raw)
    deps["payload"]=arts["workload_payload.py"]
    dependencies=save("fixture.dependencies.json",encode(deps))
    source=freeze["sources"]["check_full_chain.py"]
    raw,_=pin(Path(source["path"]),source["sha256"])
    old=b"    return lease,sources,read_requests,holder[\"file_id\"],t01,all_originals,read_calls"
    revised=b"    return lease,tuple(sources),read_requests,holder[\"file_id\"],t01,all_originals,read_calls"
    assert raw.count(old)==1
    candidate=raw.replace(old,revised)
    code=save("check_full_chain.py",candidate)
    ns={"__file__":code["path"],"__name__":"_v946_precreate_scope_only"}
    exec(compile(candidate,code["path"],"exec",dont_inherit=True),ns)

    def unavailable(*args,**kwargs):
        raise AssertionError("V946_PREFLIGHT_MUST_NOT_SEND_OR_DUPLICATE")

    callbacks={name:unavailable for name in ("verify_recipient","verify_source","duplicate_readonly","confirm_retired","write_reply")}
    with ExitStack() as stack:
        deps, records, reads, identify, t01, all_originals, calls=ns["hold_W_sources"](stack)
        assert len(all_originals)==106 and isinstance(records,tuple) and len(records)==17 and len(t01)==6
        for handle,row in records:
            assert identify(handle)==row["identity"]
        issuer=deps["window"]["IssuerSerialWindow"]
        try:
            issuer(list(records),**callbacks)
        except ValueError as error:
            assert str(error)=="R56_ISSUER_SOURCE_WINDOW"
        else:
            raise AssertionError("invalid list was accepted")
        window=issuer(records,**callbacks)
        assert window.state=="AWAITING_REQUEST" and window.duplicate_calls==window.completed==0 and window.outstanding is None
        assert window.sources==records
    for side_effect in ("fixture.intent.json","fixture.events.jsonl","nested_chain.actual.json","outputs"):
        assert not (HERE/side_effect).exists()
    actual={"schema":"g2-v946-r56-window-tuple-precreate-controls/1","state":"ACTUAL_SOURCE_TUPLE_ADMITTED_WITH_NO_LEASE_ISSUED",
            "prior_frozen":prior_ref,"prior_stop":stop_ref,"prior_events":trace_ref,
            "prior_role_creation_count":len(spawned),"prior_prefix_roles":actual_prefixes,"test_candidate":code,
            "dependency_reference":dependencies,"role_entry_dependencies":arts,"sources":106,"serial_sources":17,
            "T01_sources":6,"read_calls":calls,"read_requests":reads,"list_refusal":"R56_ISSUER_SOURCE_WINDOW",
            "lease_duplicates":0,"ordinary_role_starts":0,"formal_R56_starts":0,"protected_writes":0,
            "scope":"Current original handles and actual constructor. No request, role launch or final release was executed."}
    actual_ref=save("tuple_preflight.actual.json",encode(actual))
    print(json.dumps({"state":actual["state"],"prior_role_starts":actual["prior_role_creation_count"],
                      "serial_sources":actual["serial_sources"],"actual":actual_ref},ensure_ascii=False))


if __name__=="__main__":
    main()
