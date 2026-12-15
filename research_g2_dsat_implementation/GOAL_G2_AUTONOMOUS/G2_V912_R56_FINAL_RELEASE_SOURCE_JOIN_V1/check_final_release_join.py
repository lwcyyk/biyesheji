"""Verify the exact staged admission change using in-memory lease callbacks."""

import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROLES = ("ROOT", "H", "L", "W")
IMAGE = {"path": r"C:\fixture\runtime.dll", "bytes": 32, "sha256": "1" * 64, "identity": "2" * 48}
LOCAL = {"path": r"C:\fixture\local.py", "bytes": 24, "sha256": "3" * 64}
CERT = {"path": r"C:\fixture\catalogue.json", "bytes": 64, "sha256": "4" * 64}
HOLDER = {"pid": 4242, "created": "101"}
RECIPIENT = {"pid": 4243, "created": "102"}
ATTEMPT = "a" * 64
EXACT = (1).to_bytes(4, "little") + b"CLOSE-OK"


def exact(path, expected):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == expected, path
    return raw


def defs(row):
    path = Path(row["path"])
    content = exact(path, row["sha256"])
    assert len(content) == row["bytes"]
    module = {"__name__": "_v912_local_definitions", "__file__": str(path)}
    exec(compile(content, str(path), "exec", dont_inherit=True), module)
    return SimpleNamespace(**module)


def assert_refusal(action, label):
    try:
        action()
    except ValueError as error:
        assert str(error) == label, str(error)
        return label
    raise AssertionError(label)


def run_case(startup, catalogue, role, response, expect, *, updated):
    offer = {"schema":"r56-shared-runtime-images/1", "role":role, "attempt":ATTEMPT,
             "certificate":CERT,"holder":HOLDER,"recipient":RECIPIENT,"files":[IMAGE]}
    raw = json.dumps(offer, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    events = []

    def original_pair():
        return {"holder": HOLDER.copy(), "recipient": RECIPIENT.copy()}

    def reserve(value):
        assert value["source_transfers"] == 1 and value["simultaneous_source_handles"] == 2
        assert value.get("issuer_final_release_wire_bytes", 0) == (12 if updated else 0)
        return True

    def acquire(ordinal, row):
        assert ordinal == 1 and row["identity"] == IMAGE["identity"]
        events.append("acquire_model_lease")
        return 7

    def release(ordinal, row):
        assert ordinal == 1 and row["identity"] == IMAGE["identity"]
        events.append("local_close_report")

    def map_model(_backend, _paths, selected, acquire_source, release_source):
        assert len(selected) == 1 and selected[0]["identity"] == IMAGE["identity"]
        assert acquire_source(1, selected[0]) == 7
        release_source(1, selected[0])
        return {"all_leases_closed":True,"local_mapped_source_handle_peak":2,"acquired_leases":1,
                "explicit_full_body_read_requests":0,
                "matched":[{"path":IMAGE["path"],"identity":IMAGE["identity"],"status":0,"lease_closed":True}]}

    def receive(width):
        assert events == ["acquire_model_lease", "local_close_report"] and width == 12
        events.append("issuer_release_read")
        return response

    binding = {"attempt":ATTEMPT,"role":role,"offer_bytes":raw,"approved_offer_sha256":sha256(raw).hexdigest(),
               "observe_originals":original_pair,"reserve_serial_window":reserve,"acquire_source":acquire,
               "release_source":release}
    if updated:
        binding["receive_final_release"] = receive
    joined = startup.install(role,binding,object(),catalogue,SimpleNamespace(verify_serial_images=map_model))

    def read_local(row):
        assert row == LOCAL
        events.append("local_body_continuation")

    def evaluate():
        joined.read_catalogue(role,CERT,[IMAGE,LOCAL],read_local)

    if expect:
        assert_refusal(evaluate, expect)
        assert joined.state == "UNKNOWN_NO_RETRY" and "local_body_continuation" not in events
    else:
        evaluate()
        joined.before_success_receipt()
        assert joined.state == "ROLE_SUCCESS_CUSTODY_CHECKED" and events[-1] == "local_body_continuation"
    assert events.count("issuer_release_read") == int(updated)
    assert_refusal(evaluate, "SHARED_CATALOGUE_ALREADY_SPENT")
    return {"role":role,"state":joined.state,"events":events,"issue":expect}


def final_reader(grant_module, reject_endpoint):
    reader = object.__new__(grant_module.GrantReader)
    reader.state = "AUTHENTICATED_OFFER_BYTES_READY"
    reader.final_release_state = "CREATED"
    reader.offer_reader, reader.grant_reader, reader.parent_original, reader.issuer_original = 10, 11, 12, 13
    reader.issuer_birth = HOLDER.copy()
    events = []

    def verify(endpoint, original, birth):
        assert endpoint == 14 and original == reader.issuer_original and birth == HOLDER
        events.append("issuer_endpoint_check")
        if reject_endpoint:
            raise ValueError("FIXTURE_UNBOUND_ENDPOINT")

    def exact_read(endpoint, width):
        assert (endpoint,width) == (14,12)
        events.append("read")
        return EXACT

    reader.verify_endpoint, reader.exact = verify, exact_read
    if reject_endpoint:
        assert_refusal(lambda: reader.receive_final_release(14, 12), "FIXTURE_UNBOUND_ENDPOINT")
        assert events == ["issuer_endpoint_check"] and reader.final_release_state == "UNKNOWN_NO_RETRY"
    else:
        assert reader.receive_final_release(14, 12) == EXACT
        assert events == ["issuer_endpoint_check", "read", "issuer_endpoint_check"]
        assert reader.final_release_state == "ISSUER_FINAL_RELEASE_BYTES_READY"
    assert_refusal(lambda: reader.receive_final_release(14, 12), "R56_FINAL_RELEASE_ALREADY_SPENT_OR_UNBOUND")
    return {"state":reader.final_release_state,"events":events}


def resolver_model(module, role):
    events = []

    class Reader:
        def __init__(self, _backend, **scope):
            assert scope["role"] == role and scope["attempt"] == ATTEMPT
            self.state = "CREATED"

        def resolve(self):
            self.state = "AUTHENTICATED_OFFER_BYTES_READY"
            return b"fixture offer", "5" * 64

        def receive_final_release(self, endpoint, width):
            assert self.state == "AUTHENTICATED_OFFER_BYTES_READY" and (endpoint, width) == (14, 12)
            events.append("bound_reply_reader")
            return EXACT

    window = {"attempt": ATTEMPT, "offer_reader": 10, "grant_reader": 11}
    args = {"read_pipe": None, "reserve": None, "parent_original": 12, "issuer_original": 13,
            "parent_birth": RECIPIENT, "issuer_birth": HOLDER, "maximum_polls": 32, "deadline": 1}
    routes = {key: (lambda *unused: None) for key in ("observe_originals", "reserve_serial_window", "acquire_source", "release_source")}

    def make(routes):
        return module.AuthenticatedSerialResolver(role=role, expected_window=window, reader_type=Reader,
                                                   reader_arguments=args, serial_routes=routes, descendant_control=None)

    absent = assert_refusal(lambda: make(routes), "R56_AUTHENTICATED_SERIAL_SOURCE_SCOPE")
    bound = make({**routes, "reply_reader": 14})
    value, control = bound(role, window, object())
    assert value["receive_final_release"](12) == EXACT and control is None and events == ["bound_reply_reader"]
    return {"role": role, "missing_reply_reader": absent, "forwarded_existing_reply_reader": True}


def main():
    anchor = HERE / "candidate_source_set.json"
    staged = json.loads(exact(anchor, "ebe0f671f8eda71c976753bd700ca08beb880384a7e16a654397d14625bde38b"))
    prior_ref = staged["previous_candidate"]
    old = json.loads(exact(Path(prior_ref["path"]), prior_ref["sha256"]))
    rows = {Path(row["path"]).name: row for row in staged["files"]}
    old_startup = next(row for row in old["files"] if Path(row["path"]).name == "shared_runtime_startup.py")
    assert len(rows) == 22 and staged["formal_loader_enabled"] is False
    for item in rows.values():
        assert len(exact(Path(item["path"]), item["sha256"])) == item["bytes"]
    for label,row in staged["overlay"].items():
        assert rows[label + ".py"]["sha256"] == row["sha256"]
    ast_root = ast.parse(exact(Path(rows["direct_loader.py"]["path"]), rows["direct_loader.py"]["sha256"]))
    for entry in ast_root.body:
        if isinstance(entry, ast.Assign) and any(isinstance(x, ast.Name) and x.id == "_QUALIFIED_LOADER_READY" for x in entry.targets):
            assert ast.literal_eval(entry.value) is False
            break
    else:
        raise AssertionError("loader guard not present")
    catalogue = defs(rows["shared_runtime_catalogue.py"])
    startup = defs(rows["shared_runtime_startup.py"])
    grant = defs(rows["dual_origin_grant.py"])
    resolver = defs(rows["authenticated_serial_resolver.py"])
    baseline = run_case(defs(old_startup), catalogue, "W", b"", None, updated=False)
    normal = {role:run_case(startup,catalogue,role,EXACT,None,updated=True) for role in ROLES}
    negative = {reason:run_case(startup,catalogue,"W",response,"R56_SERIAL_STARTUP_FINAL_RELEASE",updated=True)
                for reason, response in {"missing":b"","short":EXACT[:-1],"count":b"\x02"+EXACT[1:]}.items()}
    different = final_reader(grant, True)
    matching = final_reader(grant, False)
    routes = [resolver_model(resolver, role) for role in ("H", "L", "W")]
    result = {"schema":"g2-v912-r56-final-release-source-controls/1", "state":"STAGED_GATE_CONTROLS_PASS",
              "before_integration":baseline,"staged_normal":normal,"staged_refusals":negative,
              "endpoint_refusal_model":different,"endpoint_read_order_model":matching,
              "resolver_wiring_controls":routes,
              "formal_R56_starts":0,"formal_native_starts":0,"new_role_starts":0,"protected_writes":0,
              "scope":"Staged source and in-memory controls. Live qualified reply binding and physical publication remain open."}
    with (HERE / "final_release_controls.actual.json").open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2)
        stream.write("\n")
    print(json.dumps({"state":result["state"],"normal":list(normal),"refusals":list(negative)}))


if __name__ == "__main__":
    main()
