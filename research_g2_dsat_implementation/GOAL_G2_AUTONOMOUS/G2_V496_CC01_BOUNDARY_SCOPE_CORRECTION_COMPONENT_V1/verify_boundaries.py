"""Scoped CC01 boundary controls using the frozen functions and synthetic inputs."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import types

SOURCE = Path(r"D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py")
DECISION = Path(r"D:\毕业设计\research_g2_dsat_implementation\2026-11-18_r61\R61_CC01_DECISION_RECORD.json")
SOURCE_SHA = "bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73"
DECISION_SHA = "073acf19fef7ea98ae655cb0ff191597bdeddb13fce8c3bafda92b22eefe9824"


def need(value, label):
    if not value:
        raise AssertionError(label)


def locked(path, digest):
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == digest, "LOCKED_INPUT_CHANGED")
    return raw


def refusal(namespace, code, function):
    try:
        function()
    except namespace["Refusal"] as error:
        need(error.args and error.args[0] == code, "WRONG_REFUSAL:" + repr(error.args))
        return code
    raise AssertionError("MISSING_REFUSAL:" + code)


def synthetic_resources(g):
    roles = g["ROLES"]
    artifacts = {name: 4096 for name in g["FILES"]}
    artifacts["SOURCE_AND_PLATFORM_LOCK.json"] = 262144
    artifacts["NATIVE_CALL_WITNESS.jsonl"] = 65536
    limits = [
        {role: {"clock": 10, "control": 10, "messages": 10} for role in roles},
        {role: {"io": 100, "read_bytes": 1000000, "native": 100, "polls": 100} for role in roles},
        {"jobs": 3, "children_total": 3, "children_live": 3, "reader_threads": 9,
         "watchdog_threads": 1, "queue_items": 8, "handles": {role: 9 for role in roles}},
        {"new_directories": 2},
        {"per_role": {role: {"working_set_bytes": 1, "commit_bytes": 1} for role in roles},
         "tree_commit_bytes": 4},
        {"per_role": {"P": 1000000, "H_s": 1000, "L_s": 1000, "W_s": 1000},
         "joint_payload_bytes": 1500000},
        {"artifact_caps": artifacts, "frame_bytes": 128, "failure_reserve_bytes": 1024},
        {"work_seconds": 20, "read_seconds": 25, "hard_seconds": 30,
         "outer_work_seconds": 90, "outer_read_seconds": 115, "outer_hard_seconds": 120,
         "runs": 1, "automatic_reruns": 0},
    ]
    rows = [{"approved_limit": value} for value in limits]
    profile = {
        "profile_id": "R60-A-S128000-C4096-M4096-v1",
        "profile_sha256": "8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895",
        "event_id": "R61-CC01-APPROVE-001",
        "event_sha256": "0b426a74ccdff8a88c163d082afbac9100eb4861d44821f98a55feb5ace45ecd",
        "raw_pair_max_bytes": 128000,
        "empty_hex_context_max_bytes": 4096,
        "full_archive_manifest_refs_max_bytes": 4096,
        "inline_A_slice_proposal": 262144,
        "A_package_envelope_proposal": 655360,
        "global_evidence_bytes_unchanged": 2097152,
    }
    return ({"cc01_profile": copy.deepcopy(profile), "external_start_monotonic": 1},
            rows, {"cc01_profile": copy.deepcopy(profile), "approved_limits": copy.deepcopy(limits)}, profile)


def full_admission_fixture(g):
    rows = []
    for index, (name, unit) in enumerate(zip(g["RESOURCE_NAMES"], g["RESOURCE_UNITS"]), 1):
        value = {"P": {"io": 10000, "read_bytes": 33554432}} if index == 2 else {"placeholder": 1}
        rows.append({"resource_id": "R" + str(index), "original_name": name, "unit": unit,
                     "approval_status": "APPROVED", "approved_limit": value})
    return {"resources": rows, "approved": True, "execution_authorized": True, "native_probe_authorized": True}


def input_state():
    return {"stage": "PRE_WRITER_REJECTED", "policy_raw": "UNREAD", "approval_raw": "UNREAD",
            "writer_received": False, "archive_reference_status": "UNAVAILABLE",
            "recovery": "EVIDENCE_INCOMPLETE", "policy_observed_bytes": None,
            "approval_observed_bytes": None, "context_observed_bytes": None}


def run_admit(g, policy_raw, approval_raw, expected, *, approval_failure=None):
    calls = []
    parsed = []
    original_read, original_json = g["read_input"], g["json"]

    def reader(name, *args):
        calls.append(name)
        g["INPUT"]["calls"] += 1
        if name == "approval" and approval_failure is not None:
            raise approval_failure
        raw = policy_raw if name == "policy" else approval_raw
        g["INPUT"]["bytes"] += len(raw)
        return raw

    def parse(raw):
        parsed.append(len(raw))
        return json.loads(raw)

    g["read_input"] = reader
    g["json"] = types.SimpleNamespace(loads=parse)
    g["INPUT"] = {"calls": 0, "bytes": 0, "meter": None, "cc01_input_state": input_state()}
    args = types.SimpleNamespace(policy="policy", approval="approval", approval_sha256="0" * 64, role="P")
    try:
        failure = None
        try:
            g["admit"](args)
        except BaseException as error:
            failure = error
        if approval_failure is not None:
            need(failure is approval_failure, "ORIGINAL_APPROVAL_ERROR_LOST")
        else:
            need(isinstance(failure, g["Refusal"]) and failure.args[0] == expected, "ADMIT_REFUSAL")
        return {"refusal": type(failure).__name__ if approval_failure else expected,
                "reads": calls, "parse_lengths": parsed, "evidence": dict(g["INPUT"]["cc01_input_state"])}
    finally:
        g["read_input"], g["json"] = original_read, original_json


class HexBytes(bytes):
    observed = None

    def hex(self):
        self.observed.append(len(self))
        return super().hex()


class FakeWriter:
    def __init__(self, g):
        self.context = {}
        self.caps = {name: 4096 for name in g["FILES"]}
        self.caps["SOURCE_AND_PLATFORM_LOCK.json"] = 262144
        self.caps["NATIVE_CALL_WITNESS.jsonl"] = 65536
        self.prefix = {"confirmed": 0, "unknown": 0}
        self.writes = []

    def write(self, name, data):
        self.writes.append((name, data))


def controller_slice(g, tree, profile, *, context_size, raw_a, raw_b, mutate=None):
    func = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "controller")
    start = next(i for i, node in enumerate(func.body) if isinstance(node, ast.Assign) and
                 any(isinstance(target, ast.Name) and target.id == "profile" for target in node.targets))
    end = next(i for i, node in enumerate(func.body) if isinstance(node, ast.Expr) and
               isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute) and
               isinstance(node.value.func.value, ast.Name) and node.value.func.value.id == "writer" and
               node.value.func.attr == "write")
    executable = ast.Module(body=copy.deepcopy(func.body[start:end + 1]), type_ignores=[])
    ast.fix_missing_locations(executable)
    writer = FakeWriter(g)
    lock = {"original_policy_hex": "", "original_approval_hex": "", "pad": ""}
    base = len(g["canonical"](lock))
    need(context_size >= base, "CONTEXT_FIXTURE")
    lock["pad"] = "x" * (context_size - base)
    need(len(g["canonical"](lock)) == context_size, "CONTEXT_FIXTURE_SIZE")
    tracked = []
    a, b = HexBytes(raw_a), HexBytes(raw_b)
    a.observed = tracked
    b.observed = tracked
    resource = [{}, {}, {}, {}, {},
                {"approved_limit": {"per_role": {"P": 1000000, "H_s": 1000, "L_s": 1000, "W_s": 1000},
                                    "joint_payload_bytes": 1500000}},
                {"approved_limit": {"artifact_caps": writer.caps, "frame_bytes": 128,
                                    "failure_reserve_bytes": 1024}}]
    policy = {"_raw": a, "_approval_raw": b, "_cc01_profile": profile, "resources": resource}
    meter = types.SimpleNamespace(limits={"payload": 1000000}, used={"payload": 0})
    local = {"policy": policy, "meter": meter, "writer": writer,
             "lock_name": "SOURCE_AND_PLATFORM_LOCK.json", "lock_record": lock}
    if mutate is not None:
        mutate(local)
    g["INPUT"]["cc01_input_state"] = input_state()
    error = None
    try:
        execution_scope = dict(g)
        execution_scope.update(local)
        exec(compile(executable, str(SOURCE), "exec"), execution_scope, execution_scope)
    except g["Refusal"] as caught:
        error = caught.args[0]
    output = writer.writes[0][1] if writer.writes else None
    return {"error": error, "hex_calls": list(tracked), "writes": len(writer.writes),
            "context_observed": g["INPUT"]["cc01_input_state"]["context_observed_bytes"],
            "writer_received": g["INPUT"]["cc01_input_state"]["writer_received"],
            "output": output, "local": local}


def main():
    raw = locked(SOURCE, SOURCE_SHA)
    decision_raw = locked(DECISION, DECISION_SHA)
    tree = ast.parse(raw)
    g = {"__name__": "_cc01_boundary_component", "__file__": str(SOURCE)}
    exec(compile(raw, str(SOURCE), "exec"), g)
    g["runtime"]()
    observed = {}
    original_pinned = g["pinned"]

    def decision_pin(reference, category):
        need(reference["sha256"] == DECISION_SHA and reference["bytes"] == len(decision_raw) and
             category == "control", "DECISION_PIN")
        return decision_raw

    g["pinned"] = decision_pin
    try:
        policy, rows, certificate, profile = synthetic_resources(g)
        g["validate_limits"](policy, rows, certificate, 128000)
        need(policy["_cc01_profile"] == profile, "PROFILE_BINDING")
        observed["S_128000_validate"] = "PASS"
        policy, rows, certificate, _ = synthetic_resources(g)
        observed["S_128001_validate"] = refusal(g, "CC01_INPUT_DOMAIN_EXCEEDED",
            lambda: g["validate_limits"](policy, rows, certificate, 128001))
        for kind in ("policy", "certificate", "type"):
            policy, rows, certificate, _ = synthetic_resources(g)
            if kind == "policy":
                policy["cc01_profile"]["profile_sha256"] = "0" * 64
            elif kind == "certificate":
                certificate["cc01_profile"]["raw_pair_max_bytes"] += 1
            else:
                certificate["cc01_profile"]["raw_pair_max_bytes"] = 128000.0
            observed["profile_" + kind] = refusal(g, "CC01_PROFILE_MISMATCH",
                lambda: g["validate_limits"](policy, rows, certificate, 1))
        policy, rows, certificate, _ = synthetic_resources(g)
        g["pinned"] = lambda *_: (_ for _ in ()).throw(OSError("synthetic decision read"))
        observed["decision_read_failure"] = refusal(g, "CC01_APPROVAL_UNVERIFIED",
            lambda: g["validate_limits"](policy, rows, certificate, 1))
        g["pinned"] = decision_pin
        policy, rows, certificate, _ = synthetic_resources(g)
        altered = json.loads(decision_raw)
        altered["approval_events"][0]["decision"] = "DENY"
        g["pinned"] = lambda *_: json.dumps(altered).encode()
        observed["decision_content_mismatch"] = refusal(g, "CC01_APPROVAL_UNVERIFIED",
            lambda: g["validate_limits"](policy, rows, certificate, 1))
    finally:
        g["pinned"] = original_pinned

    raw_policy = json.dumps(full_admission_fixture(g), separators=(",", ":")).encode()
    approval = b'{"a":0}'
    for total in (128000, 128001):
        padded = raw_policy + b" " * (total - len(approval) - len(raw_policy))
        expected = "APPROVAL_PIN" if total == 128000 else "CC01_INPUT_DOMAIN_EXCEEDED"
        row = run_admit(g, padded, approval, expected)
        need(row["reads"] == ["policy", "approval"] and row["parse_lengths"] == [len(padded)] and
             row["evidence"]["approval_observed_bytes"] == len(approval), "PAIR_GATE_ORDER")
        observed["admit_pair_" + str(total)] = row
    oversized = run_admit(g, b" " * 128001, approval, "CC01_INPUT_DOMAIN_EXCEEDED")
    need(oversized["reads"] == ["policy"] and not oversized["parse_lengths"] and
         oversized["evidence"]["approval_raw"] == "UNREAD", "POLICY_GATE_ORDER")
    observed["policy_128001"] = oversized
    for sample in (b'{"x":0}', b'{"y":1}'):
        row = run_admit(g, sample, approval, "RESOURCE_LIMIT_NOT_APPROVED")
        need(row["reads"] == ["policy"] and row["evidence"]["policy_observed_bytes"] == 7 and
             row["evidence"]["approval_raw"] == "UNREAD", "SEVEN_BYTE_ORDER")
        observed["seven_bytes_" + sample.decode()] = row
    error = OSError("synthetic approval read")
    row = run_admit(g, raw_policy, b"", None, approval_failure=error)
    need(row["evidence"]["approval_raw"] == "EVIDENCE_UNKNOWN" and
         row["evidence"]["approval_observed_bytes"] is None, "APPROVAL_UNKNOWN")
    observed["approval_read_failure"] = row

    def check_slice(label, context, raw_a, raw_b, expected, mutate=None):
        row = controller_slice(g, tree, profile, context_size=context, raw_a=raw_a, raw_b=raw_b, mutate=mutate)
        need(row["error"] == expected, label + ":wrong_result")
        if expected is None:
            need(row["writes"] == 1 and len(row["hex_calls"]) == 2 and row["writer_received"], label + ":write")
            output = json.loads(row["output"])
            need(bytes.fromhex(output["original_policy_hex"]) == raw_a and
                 bytes.fromhex(output["original_approval_hex"]) == raw_b, label + ":lossless")
        else:
            need(row["writes"] == 0 and row["hex_calls"] == [] and not row["writer_received"], label + ":early")
        observed[label] = {"result": "PASS" if expected is None else expected,
                           "context_observed": row["context_observed"], "hex_calls": row["hex_calls"],
                           "writes": row["writes"], "output_bytes": len(row["output"]) if row["output"] else 0}

    check_slice("C_4096", 4096, b'{"x":0}', b'{"y":1}', None)
    check_slice("C_4097", 4097, b'{"x":0}', b'{"y":1}', "CC01_CONTEXT_DOMAIN_EXCEEDED")
    check_slice("S_128000_full", 4096, b"p" * 64000, b"a" * 64000, None)
    check_slice("S_128001_full", 4096, b"p" * 64000, b"a" * 64001, "CC01_INPUT_DOMAIN_EXCEEDED")
    check_slice("raw_BOM_white_LF", 256, b"\xef\xbb\xbf{\"x\":0}\r\n", b" \n{\"a\":0}\n", None)

    def short_artifact(local):
        local["writer"].caps[local["lock_name"]] = 4096 + 28 - 1
    check_slice("artifact_one_byte_short", 4096, b'{"x":0}', b'{"y":1}', "CAPACITY_REJECTED", short_artifact)

    def payload_cap(delta):
        def change(local):
            writer, meter, policy = local["writer"], local["meter"], local["policy"]
            other = sum(value for name, value in writer.caps.items() if name != local["lock_name"])
            exact = 4096 + 28 + other + 4 * (4 + 128)
            meter.limits["payload"] = exact + delta
            policy["resources"][5]["approved_limit"]["per_role"]["P"] = exact + delta
        return change
    check_slice("joint_payload_one_byte_short", 4096, b'{"x":0}', b'{"y":1}',
                "CAPACITY_REJECTED", payload_cap(-1))
    check_slice("joint_payload_exact", 4096, b'{"x":0}', b'{"y":1}', None, payload_cap(0))
    check_slice("witness_reserve_exact", 4096, b'{"x":0}', b'{"y":1}', None,
                lambda x: x["writer"].prefix.update(confirmed=65536 - 1024))
    check_slice("witness_reserve_one_over", 4096, b'{"x":0}', b'{"y":1}', "CAPACITY_REJECTED",
                lambda x: x["writer"].prefix.update(confirmed=65536 - 1024 + 1))
    check_slice("witness_unknown", 4096, b'{"x":0}', b'{"y":1}', "CAPACITY_REJECTED",
                lambda x: x["writer"].prefix.update(unknown=1))
    return {"state": "PASS_SCOPED_FROZEN_CC01_BOUNDARIES", "source_sha256": SOURCE_SHA,
            "decision_sha256": DECISION_SHA, "cases": observed,
            "scope": "Direct frozen admit and validate_limits functions with synthetic reads and limits; exact controller AST slice with in-memory writer. No Native, Job, child, policy original, protected write, or full B-H proof.",
            "counterfactual_metadata": "M is hardcoded zero in the frozen controller. Nonzero M boundary remains a conditional arithmetic claim.",
            "formal_native_starts": 0, "protected_writes": 0}


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=True, separators=(",", ":")))
