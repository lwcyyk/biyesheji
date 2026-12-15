"""Verify the selected protected code original and exercise ordered lookup in memory."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from types import ModuleType, SimpleNamespace as Box


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PREDECESSOR = ROOT / "G2_V877_PARTIAL_LEDGER_V1.json"
CANDIDATE = HERE / "published_original_lookup.py"


def digest(data):
    return sha256(data).hexdigest()


def pinned(row):
    data = Path(row["path"]).read_bytes()
    assert len(data) == row["bytes"] and digest(data) == row["sha256"]
    return data


def expect(fn, issue):
    try:
        fn()
    except ValueError as error:
        assert str(error) == issue, str(error)
    else:
        raise AssertionError("Unexpected acceptance: " + issue)


class ReadOnlyObservedApi:
    def __init__(self, api):
        self.original = api
        self.reads = []

    def __getattr__(self, name):
        return getattr(self.original, name)

    def open(self, *args, **kwargs):
        raise AssertionError("Verifier tried to reopen the publication path")

    def read(self, handle, width):
        self.reads.append(width)
        return self.original.read(handle, width)


def verify_actual(candidate):
    record = ROOT / "G2_V871_PARTIAL_ACCEPTANCE_V1.json"
    v871 = json.loads(record.read_bytes())
    readback = json.loads(pinned(v871["native"]["independent_readback"]))
    actual = next(row for row in readback["objects"] if row["role"] == "LateManagerPlan")
    reference = {key: actual[key] for key in ("path", "identity", "bytes", "sha256")}
    sdk_path = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
    support = ModuleType("_v878_readonly_support")
    support.__file__ = str(sdk_path)
    sdk_input = {"path": str(sdk_path), "bytes": 15435,
                 "sha256": "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df"}
    exec(compile(pinned(sdk_input), str(sdk_path), "exec", dont_inherit=True), support.__dict__)
    sdk, api = support.sdk_api()
    def check_time():
        assert sdk.moment_ns() < api.budget.work_until_ns

    with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
        path = Path(reference["path"])
        original = held.enter_context(api.open(path, 0x80020080, share=1))
        view = ReadOnlyObservedApi(api)
        stale = reference | {"identity": "0" * 48}
        expect(lambda: candidate["verify_lease"](view, ordinary, original, stale, 8192, check_time),
               "PUBLISHED_ORIGINAL_FILE_ID")
        assert not view.reads and not original.closed
        start = api.budget.snapshot()
        facts = candidate["verify_lease"](view, ordinary, original, reference, 8192, check_time)
        end = api.budget.snapshot()
        assert view.reads == [6476, 1] and not original.closed and facts["identity"] == reference["identity"]
    final = api.budget.snapshot()
    assert final["live_handles"] == final["write_requests"] == final["process_starts"] == 0
    return {"actor": actor, "protected_document_surrogate": reference, "same_handle_body_and_eof_requests": view.reads,
            "verification_open_attempts": 0, "wrong_identity_before_read": True,
            "selected_verification_meter": {key: end[key] - start[key] for key in ("calls", "read_requests", "write_requests")},
            "harness_final_meter": final}


def verify_order(candidate):
    directory = HERE / "MODEL_ONLY_DO_NOT_CREATE"
    assert not directory.exists()
    ctx = {role + "_pid": 200 + i for i, role in enumerate(("issuer", "entry", "observer"))}
    publisher = {"pid": 100, "created": 123, "in_job": False}
    parent = Box(closed=False)
    ordinary = Box(closed=False)
    originals = {leaf: Box(closed=False, leaf=leaf, bytes=b"TEST STRING ONLY", read_count=0)
                 for leaf, _ in candidate["DOCUMENTS"]}
    refs = {leaf: {"path": str(directory / leaf), "bytes": len(original.bytes), "identity": str(number) * 48,
                  "sha256": digest(original.bytes)} for number, (leaf, original) in enumerate(originals.items(), 1)}
    calls = []
    def identity(handle, path, **kw):
        return {"identity": "a" * 48, "bytes": 0} if kw.get("directory") else refs[handle.leaf]
    def read(handle, request):
        handle.read_count += 1
        calls.append(request)
        return handle.bytes if handle.read_count == 1 else b""
    api = Box(identity=identity, descriptor=lambda _: {"owner": "S-1-5-32-544", "protected": True,
        "raw": b"TEST", "sha256": "b" * 64}, allowed_mask=lambda *args: 0, read=read,
        source_end_identity=lambda *args: None, budget=Box(work_until_ns=100))
    sapi = Box(moment_ns=lambda: 1, canonical=lambda value: json.dumps(value, sort_keys=True).encode())
    registration = Box(live_shape=lambda value: value == publisher, verify_original=lambda *args: publisher.copy())
    def receipt(leaf, request_sha256, deadline):
        assert deadline == 99
        return {"lease": originals[leaf], "reference": refs[leaf], "request_sha256": request_sha256}
    def lookup(source):
        return candidate["PublishedPrecommitLookup"](sapi, api, registration, directory_original=parent,
            directory_ref={"path": str(directory), "identity": "a"*48,"descriptor_sha256": "b"*64,"ordinary_maximum":0},
            ordinary=ordinary, publisher_original=Box(closed=False), publisher_birth=publisher, receive_publication=source)
    candidate["require_read_lease"] = lambda *_: None
    stale = lookup(lambda leaf, request, due: receipt(leaf, "0" * 64, due))
    expect(lambda: stale("manifest.json", ctx, 99), "PUBLISHED_LOOKUP_REQUEST_OR_LEASE")
    expect(lambda: stale("manifest.json", ctx, 99), "PUBLISHED_LOOKUP_ALREADY_SPENT")
    assert not calls and len(stale.attempts) == 1 and not stale.attempts[0].closed
    passed = lookup(receipt)
    for leaf, _ in candidate["DOCUMENTS"]:
        assert passed(leaf, ctx, 99) == refs[leaf]
    assert len(calls) == 6 and len(passed.attempts) == 3 and not directory.exists()
    assert all(not lease.closed for lease in passed.attempts)
    expect(lambda: passed("manifest.json", ctx, 99), "PUBLISHED_LOOKUP_ALREADY_SPENT")
    return {"three_ordered_model_references": passed.index, "stale_request_reads": 0,
            "stale_retries": "REFUSED", "model_body_eof_request_sizes": calls}


def main():
    raw = CANDIDATE.read_bytes()
    candidate = {}
    exec(compile(raw, str(CANDIDATE), "exec", dont_inherit=True), candidate)
    result = {"schema": "g2-v878-original-lookup-ordinary-and-model/1", "state": "PASS_ACTUAL_ORIGINAL_AND_MODEL_LOOKUP",
              "candidate_sha256": digest(raw), "ordinary_actual": verify_actual(candidate),
              "ordered_reference_model": verify_order(candidate),
              "documents_issued": 0, "protected_writes": 0, "formal_native_starts": 0}
    with (HERE / "published_lookup.controls.actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
