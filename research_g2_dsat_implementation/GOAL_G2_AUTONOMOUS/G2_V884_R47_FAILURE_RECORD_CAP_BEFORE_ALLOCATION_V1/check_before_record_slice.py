"""Replay the two archival routes and verify the early record-size guard."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RECORD_LIMIT = 98304
WITNESS_LIMIT = 524288


def ref(path, raw=None):
    raw = path.read_bytes() if raw is None else raw
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def exact(row):
    path = Path(row["path"])
    raw = path.read_bytes()
    assert ref(path, raw) == row
    return raw


def compile_definitions(pin):
    scope = {"__file__": pin["path"], "__name__": "_v884_selected_archive"}
    exec(compile(exact(pin), pin["path"], "exec", dont_inherit=True), scope)
    return scope


class SliceObserved(bytes):
    def __new__(cls, raw):
        instance = super().__new__(cls, raw)
        instance.slices = []
        return instance

    def __getitem__(self, key):
        if isinstance(key, slice):
            self.slices.append(key)
        return super().__getitem__(key)


def formed_line(module, count):
    row = {"schema": "r45-supervisor-witness/1", "seq": 1, "previous_sha256": module["EMPTY_HEAD"],
           "stage": "MODEL_SINGLE_RECORD", "value": {"payload": ""}}
    render = module["canonical"]
    def encoded():
        checksum = sha256(render(row)).hexdigest()
        body = render({**row, "sha256": checksum}) + b"\n"
        return body, {"sequence": 1, "bytes": len(body), "sha256": checksum}
    bare, _ = encoded()
    row["value"]["payload"] = "x" * (count - len(bare))
    body, marker = encoded()
    assert len(body) == count and marker["bytes"] == count
    return body, marker


def replay(archive, route, revision):
    acceptance = json.loads((ROOT / f"G2_{revision}_PARTIAL_ACCEPTANCE_V1.json").read_bytes())
    e = acceptance["evidence"]
    if revision == "V856":
        terminal = json.loads(exact(e["original_supervisor_terminal"]))
        witness_ref = e["supervisor_witness"]
        witness = exact(witness_ref)
        final = json.loads(witness.splitlines()[-1])["value"]
        policy_sha = final["policy_digest"]
    else:
        terminal = json.loads(exact(e["supervisor_terminal"]))
        witness_ref = e["physical_witness"]
        exact(witness_ref)
        policy_sha = json.loads(exact(e["stdout"]))["policy_sha256"]
    return route["archive_original"](
        type("BoundArchive", (), archive), terminal, exact(e["stdout"]), exact(e["stderr"]),
        policy_sha256=policy_sha, supervisor_sha256="b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931",
        witness_path=Path(witness_ref["path"]), witness_cap=WITNESS_LIMIT, record_cap=RECORD_LIMIT,
        stderr_cap=8192, child_stream_caps={"stdout":16384,"stderr":8192},
        hold_read=lambda path: path.open("rb", buffering=0),
    )


def main():
    v883 = json.loads((ROOT / "G2_V883_PARTIAL_ACCEPTANCE_V1.json").read_bytes())
    draft = json.loads((ROOT / "G2_V858_R47_RESOURCE_EVIDENCE_DRAFT_V1/resource.evidence.unapproved.json").read_bytes())
    old_archive = compile_definitions(v883["r47"]["candidate"])
    old_route = compile_definitions(draft["inputs"]["archive_router"])
    candidate_pin, router_pin = ref(HERE / "archive_receipt_r884.py"), ref(HERE / "terminal_archive_v884.py")
    assert candidate_pin["sha256"] == "fa787e683fe553ef3c700ea3f06dd3b8fc097f5fa5eb60ab653b4a077b0428cf"
    assert router_pin["sha256"] == "fca8be11653ffda12e24be9ba7c02d483640addb527dd921bfa2f83c463b749e"
    new_archive, new_route = compile_definitions(candidate_pin), compile_definitions(router_pin)
    actual = {}
    for revision in ("V856", "V857"):
        old, new = replay(old_archive, old_route, revision), replay(new_archive, new_route, revision)
        assert old == new
        actual[revision] = {key: new[key] for key in ("state", "disposition", "witness_bytes", "retained_bytes",
                         "retained_unconfirmed_suffix_bytes", "witness_read_requested", "witness_requested") if key in new}

    allowed_raw, allowed = formed_line(new_archive, RECORD_LIMIT)
    assert new_archive["verify_prefix"](allowed_raw, allowed, record_cap=RECORD_LIMIT) == "MODEL_SINGLE_RECORD"
    larger_raw, larger = formed_line(new_archive, RECORD_LIMIT + 1)
    trace = SliceObserved(larger_raw)
    assert old_archive["verify_prefix"](larger_raw, larger) == "MODEL_SINGLE_RECORD"
    try:
        new_archive["verify_prefix"](trace, larger, record_cap=RECORD_LIMIT)
    except ValueError as error:
        assert str(error) == "R47_OUTER_FAILURE_RECORD_CAP" and not trace.slices, (str(error), trace.slices)
    else:
        raise AssertionError("Oversize approved record accepted")
    assert new_archive["verify_prefix"](larger_raw, larger) == "MODEL_SINGLE_RECORD"

    result = {"schema":"g2-v884-r47-record-cap-before-slice/1","state":"PASS_R47_FAILURE_ROUTING_PREALLOCATION_GUARD",
              "candidates":{"archive":candidate_pin,"router":router_pin},"same_original_replays":actual,
              "registered_slot":{"witness_limit":WITNESS_LIMIT,"record_limit":RECORD_LIMIT,
                                 "old_raw_buffer_ceiling_without_record_binding":2 * WITNESS_LIMIT,
                                 "new_raw_buffer_ceiling":WITNESS_LIMIT + RECORD_LIMIT},
              "record_at_limit":"ACCEPTED","oversize_record_bytes":len(larger_raw),"oversize_slices":len(trace.slices),
              "oversize_disposition":"R47_OUTER_FAILURE_RECORD_CAP","unqualified_old_interface_preserved":True,
              "scope":"Fixed approved-shape pair and raw body/current line buffers only. Runtime and other archives not implied.",
              "protected_writes":0,"formal_native_starts":0,"formal_R47_starts":0}
    with (HERE / "failure_record_cap.controls.actual.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
        f.write("\n")
    print(json.dumps({k:result[k] for k in ("state","same_original_replays","registered_slot","oversize_slices")}))


if __name__ == "__main__":
    main()
