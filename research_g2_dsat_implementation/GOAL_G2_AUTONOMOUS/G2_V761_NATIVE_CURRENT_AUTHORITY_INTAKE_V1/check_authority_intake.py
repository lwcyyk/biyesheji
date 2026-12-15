"""Bind the current nine protected authority originals and test the first offer boundary."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
V755 = ROOT / "G2_V755_PUBLICATION_READBACK_AND_PHYSICAL_ROUTE_V1/native_current_route.actual.json"
V726 = ROOT / "G2_V726_NATIVE_PROTECTED_START_SUPPORT_INTAKE_V1/ordinary_support_and_authority_intake.actual.json"
V738 = ROOT / "G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_V1/publication.actual.json"
V542 = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
COSTS = ("calls", "read_requests", "write_requests", "tail_calls", "tail_read_requests", "tail_write_requests")


def need(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def exact(path, digest, limit=65536):
    with path.open("rb", buffering=0) as source:
        raw = source.read(limit + 1)
    need(len(raw) <= limit and sha256(raw).hexdigest() == digest, "V761_PIN:" + path.name)
    return raw


def module(path, raw, label):
    loaded = ModuleType(label)
    loaded.__file__ = str(path)
    sys.modules[label] = loaded
    exec(compile(raw, str(path), "exec", dont_inherit=True), loaded.__dict__)
    return loaded


def snapshot(api, prior):
    after = api.budget.snapshot()
    return {**{name: after[name] - prior[name] for name in COSTS}, "live_handles": after["live_handles"],
            "peak_handles_since_actor_start": after["peak_handles"]}


def refusal(action, issue):
    try:
        action()
    except ValueError as error:
        need(str(error) == issue, "V761_UNEXPECTED_REFUSAL:" + str(error))
        return str(error)
    raise RuntimeError("V761_REFUSAL_MISSING:" + issue)


def document_boundary(modules, sdk, api, token, parent):
    birth = {"created": 134411094075636605, "exited": 0, "image": r"C:\fixture.exe", "in_job": False}
    issuer, entry, observer = (dict(birth, pid=pid) for pid in (201, 202, 203))
    expected = {f"{role}_{field}": (row[field] if field == "pid" else str(row[field]))
                for role, row in (("issuer", issuer), ("entry", entry), ("observer", observer))
                for field in ("pid", "created")}
    requests, opened = [], []

    class DirectoryOnly:
        def __getattr__(self, name):
            return getattr(api, name)

        def open(self, path, access, **kwargs):
            need(Path(path) == CODE and kwargs.get("directory") is True, "V761_NONFIXTURE_DOCUMENT_OPEN")
            opened.append(str(path))
            return api.open(path, access, **kwargs)

        def read(self, *args, **kwargs):
            raise RuntimeError("V761_DOCUMENT_BYTES_FORBIDDEN_IN_COMPONENT")

    def unavailable_document(leaf, request, deadline):
        need(leaf == "manifest.json" and request == expected, "V761_ISSUANCE_REQUEST_CONTEXT")
        requests.append({"leaf": leaf, "context": request.copy()})
        return None

    def forbidden(*args):
        raise RuntimeError("V761_FIXTURE_COMMIT_OR_START")

    deadline = min(api.budget.work_until_ns, sdk.moment_ns() + 3_000_000_000)
    before = api.budget.snapshot()
    with ExitStack() as held:
        session = SimpleNamespace(sdk=sdk, api=DirectoryOnly(), held=held, ordinary=token, directory=CODE,
                                  approval_until_ns=deadline, namespace_pins=[], pins=[])
        documents = modules["AuthorityDocumentRecords"].IndependentDocumentRecords(
            session, parent, unavailable_document, forbidden, issuer, entry, observer, offer_start=forbidden)
        server = modules["AuthorityReferenceServer"].AuthorityReferenceServer(
            None, documents, CODE, issuer, entry)
        stale = {"issuer": {**issuer, "created": issuer["created"] + 1}, "entry": entry}
        stale_issue = refusal(lambda: server.manifest_response(stale, deadline), "REFERENCE_SERVER_ORIGINAL_BIRTHS")
        need(not opened and not requests and not session.namespace_pins, "V761_STALE_REQUEST_SIDE_EFFECT")
        current = {"issuer": issuer, "entry": entry}
        missing_issue = refusal(lambda: server.manifest_response(current, deadline),
                                "AUTHORITY_RECORD_ISSUED_REFERENCE_REQUIRED")
        repeat_issue = refusal(lambda: server.manifest_response(current, deadline), "AUTHORITY_RECORD_ORDER")
        need(len(requests) == len(opened) == len(session.namespace_pins) == 1 and not session.pins,
             "V761_DOCUMENT_BOUNDARY_SIDE_EFFECT")
        directory_handle, directory = session.namespace_pins[0]
        need(not directory_handle.closed and directory["identity"] == parent["identity"], "V761_DIRECTORY_ORIGINAL")
    need(directory_handle.closed, "V761_DIRECTORY_CLOSE")
    return {"stale": stale_issue, "missing_manifest": missing_issue, "repeat": repeat_issue,
            "offer_calls": requests, "directory": directory, "directory_closed": True,
            "protected_document_bytes_read": 0, "measured_metadata": snapshot(api, before),
            "scope": "Exact manifest-response and document-intake functions. The sender and supplier are fixture inputs."}


def main():
    result_path = HERE / "authority_intake.actual.json"
    need(not result_path.exists(), "V761_ALREADY_RECORDED")
    route = json.loads(exact(V755, "83a58ab04fdd138eba057ea51641c292cb2695012f5b5290daca3542b3db2578"))
    need(route["state"] == "PASS_PHYSICAL_CURRENT_NATIVE_SOURCE_ROUTE_ONLY" and not route["formal_dispatch_allowed"],
         "V761_CURRENT_ROUTE_STATE")
    current = route["selected"]
    historical = json.loads(exact(V726, "401efae793df9938a03fcd92fccb69a7196f4d62d39408dc0b40e267ced3eba2"))
    released = json.loads(exact(V738.with_name("independent_readback.actual.json"),
                                "f7cbc0854b05a97b9f9393c0f6741266d691aa66e764ae98b63defeb49980d9f"))
    prior_exit = released["independent_exit"]
    need(prior_exit["publication_path"] == str(V738) and prior_exit["native_exit"] == 0
         and prior_exit["original_close_returned"], "V761_V738_ORIGINAL_PUBLICATION")
    publication = json.loads(exact(V738, prior_exit["publication_sha256"]))
    parent = publication["parents"][-1]
    need(Path(parent["path"]) == CODE, "V761_PARENT_SCOPE")
    support = module(V542, exact(V542, "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df"),
                     "_v761_frozen_win32_support")
    sdk, api = support.sdk_api()
    role_pin = current["AuthorityModulePins"]
    role_path = Path(role_pin["path"])
    with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
        before_support = api.budget.snapshot()
        code_handle = held.enter_context(api.open(role_path, 0x80020080, share=1))
        code_fact = support.target_facts(api, code_handle, role_path, ordinary)
        need(all(code_fact[k] == role_pin[k] for k in ("identity", "bytes", "descriptor_sha256")),
             "V761_PIN_LOADER_ORIGINAL")
        body = api.read(code_handle, role_pin["bytes"])
        need(len(body) == role_pin["bytes"] and sha256(body).hexdigest() == role_pin["sha256"] and
             not api.read(code_handle, 1), "V761_PIN_LOADER_BYTES")
        api.source_end_identity(code_handle, code_fact)
        definitions = module(role_path, body, "_v761_current_authority_pins")
        del body
        support_meter = snapshot(api, before_support)
        needed = definitions.ROLE_ORDER
        frozen = {role: {name: current[role][name] for name in ("path", "bytes", "sha256")} for role in needed}
        before = api.budget.snapshot()
        def construct(selected):
            return definitions.AuthorityModulePins(sdk, api, held, ordinary, parent, selected, frozen)
        incorrect = "AUTHORITY_CODE_FROZEN_BINDING:AuthorityRegistration"
        negative = {"direct_current_index": refusal(lambda: construct(current), incorrect),
                    "historical_rows": refusal(lambda: construct(historical["selected_authority_records"]), incorrect),
                    "meter": snapshot(api, before)}
        need(all(negative["meter"][c] == 0 for c in COSTS), "V761_NEGATIVE_ADMISSION_COST")
        need(all(current[role]["ordinary_read_scope"] == "COMPILED_ONLY" and current[role]["eof"]
                 for role in needed), "V761_EVIDENCE_ROW_SCOPE")
        selected = {role: {**current[role], "role": role, "readback_state": "PASS", "descriptor_protected": True}
                    for role in needed}
        pins = construct(selected)
        loaded = pins.load_once()
        need(tuple(loaded) == needed and len(pins.originals) == 9 and
             all(loaded[role].__file__ == frozen[role]["path"] and not pins.originals[role][0].closed
                 for role in needed), "V761_LIVE_CURRENT_MODULE_ORIGINALS")
        actual_intake = snapshot(api, before)
        document = document_boundary(loaded, sdk, api, ordinary, parent)
        before_recheck = api.budget.snapshot()
        pins.recheck_originals()
        api.source_end_identity(code_handle, code_fact)
        recheck = snapshot(api, before_recheck)
    need(api.budget.live_handles == 0 and not api.budget.retained,
         "V761_ALL_ORIGINALS_CLOSED")
    result = {"state": "PASS_CURRENT_NINE_AUTHORITY_SOURCE_INTAKE_ONLY", "ordinary_actor": actor,
              "parent_ref": parent, "selected": selected, "frozen": frozen, "negative_admission": negative,
              "roles_loaded": list(loaded), "explicit_code_body_and_EOF_requests": sum(v["bytes"] + 1 for v in frozen.values()),
              "meter_support_module": support_meter, "meter_nine_original_load": actual_intake,
              "document_offer_boundary": document, "meter_final_recheck": recheck,
              "meter_after_exit_stack": api.budget.snapshot(), "all_originals_closed": True,
              "actual_authority_role_starts": 0, "formal_native_starts": 0, "protected_writes": 0,
              "formal_dispatch_allowed": False}
    with result_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(result["state"])


if __name__ == "__main__":
    main()
