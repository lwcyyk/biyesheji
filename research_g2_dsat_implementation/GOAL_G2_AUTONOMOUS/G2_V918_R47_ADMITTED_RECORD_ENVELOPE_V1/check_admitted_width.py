"""Bound the successful R845 ADMITTED record under selected preflight caps."""

import ast
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SOURCE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r845.py")
V856 = BASE / "G2_V856_PARTIAL_ACCEPTANCE_V1.json"
V917 = BASE / "G2_V917_R47_T20_PATH_AND_TERMINAL_RECORD_BOUNDS_V1/t20_and_terminal_bounds.unapproved.json"
WIDTH_FIELDS = ("file_size_before", "hashed_bytes", "read_requested", "read_returned")
ATTEMPT_FIELDS = ("attempts", "successes", "files_opened", "metadata_attempts")
READ_FIELDS = ("read_requested", "read_returned")


def pin(path, checksum, width=None):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    assert len(raw) <= 262144 and (width is None or len(raw) == width)
    assert sha256(raw).hexdigest() == checksum, path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":checksum}


def encode(value):
    return json.dumps(value,ensure_ascii=True,separators=(",",":"),sort_keys=True,allow_nan=False).encode("ascii")


def digit_surplus(count, total):
    """Maximize summed decimal widths of count counters with sum at most total."""
    widths, previous, threshold = 0, 0, 10
    while count and total >= threshold - previous:
        step = threshold - previous
        upgrades = min(count, total // step)
        widths += upgrades
        total -= upgrades * step
        if upgrades < count:
            break
        previous, threshold = threshold, threshold * 10
    return widths


def named_node(tree, name):
    return next(node for node in tree.body if getattr(node,"name",None) == name)


def assigned(tree, name):
    return next(node.value for node in tree.body if isinstance(node,ast.Assign)
                and any(isinstance(target,ast.Name) and target.id == name for target in node.targets))


def path_and_read_shape(source):
    raw, tree = source.decode(), ast.parse(source)
    validator = named_node(tree,"PolicyValidator")
    validate = named_node(validator,"validate")
    calls = [node.func.attr for node in ast.walk(validate) if isinstance(node,ast.Call)
             and isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id == "self"]
    assert calls.count("document") == 5 and calls.count("read") == 8 and calls.count("read_pe_header") == 1
    expected = assigned(validate,"expected_inputs")
    assert isinstance(expected,ast.Set) and len(expected.elts) == 8
    assert 'set(child["input_pins"]) == expected_inputs' in raw
    control_reads = calls.count("document") + calls.count("read") - 1 + len(expected.elts)
    sites = set()
    for node in ast.walk(validator):
        if (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr == "call"
                and isinstance(node.func.value,ast.Attribute) and node.func.value.attr == "io"):
            assert isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str)
            sites.add(node.args[0].value)
    for node in ast.walk(named_node(tree,"checked_path")):
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id == "metadata":
            sites.add(node.args[0].value)
    special = assigned(tree,"SYSTEM_RUNTIME_IMAGES")
    assert isinstance(special,ast.Dict) and len(special.keys) > 0
    io_fields = ast.literal_eval(assigned(named_node(tree,"ExplicitIO"),"FIELDS"))
    assert len(sites) == 19 and len(io_fields) == 13 and control_reads == 20
    return control_reads, sorted("PRE_QPC_COST/"+name for name in sites), io_fields, len(special.keys)


def byte_envelope(frame, counts, control, runtime, system, site_names, io_fields):
    value = deepcopy(frame["value"])
    cost = value["PRE_QPC_COST"]
    observed = cost["source_reads"]
    templates = {}
    for row in observed:
        key = (row["kind"], "system_metadata_buffer_requests" in row)
        if key[0] == "pe":
            templates[key] = {**row,"read_id":0}
        else:
            zero = {**row,**dict.fromkeys((*WIDTH_FIELDS,"read_calls","read_id"),0)}
            if key in templates:
                prior = templates[key]
                assert set(prior) == set(zero)
                assert all(prior[name] == zero[name] for name in prior if name not in ("path_sha256","sha256","file_identity"))
                assert len(encode(prior)) == len(encode(zero))
            templates[key] = zero
    assert len(templates) == 4 and 0 <= system <= runtime
    source_rows = ([templates[("runtime",True)]]*system + [templates[("runtime",False)]]*(runtime-system)
                   + [templates[("control",False)]]*control + [templates[("pe",False)]])
    cost["source_reads"] = source_rows
    io = cost["explicit_io"]
    zero_counts = dict.fromkeys(io_fields,0)
    io.update(callsites={name:zero_counts.copy() for name in site_names}, totals=zero_counts.copy())
    assert io["persisted_serialized_before_snapshot"] == io["uncertain_serialized_before_snapshot"] == 0
    read_cap, call_cap = counts["read_requested"], counts["io_attempts"]
    qpc_budget = {"QueryPerformanceCounter":counts["supervisor_api_calls"],"QueryPerformanceFrequency":1}
    cost["preflight_clock_queries"] = qpc_budget.copy()
    cost["wrapped_calls_before_or_at_QPC_anchor"] = qpc_budget.copy()
    u64 = (1<<64)-1
    value.update(QPC_start=u64,QPC_frequency=u64,QPC_supervision_begin=u64,host_in_job=False,
                 input_read_bytes_before_QPC=read_cap,supervisor_creation_time=u64,supervisor_pid=(1<<32)-1)
    upper_record = {**frame,"value":value,"seq":2097153}
    name_id = sum(len(str(i))-1 for i in range(1,len(source_rows)+1))
    source_digit_extras = name_id + digit_surplus(runtime+control,call_cap) + 4*digit_surplus(runtime+control,read_cap)
    io_digit_extras = sum(digit_surplus(len(site_names),cap)+len(str(cap))-1
                          for cap in ([call_cap]*4+[read_cap]*2))
    return {"runtime_rows":runtime,"control_rows":control,"header_rows":1,"system_identity_rows_upper":system,
            "serialized_fixed_fields_bytes":len(encode(upper_record))+1,
            "source_decimal_digit_extras":source_digit_extras,"io_decimal_digit_extras":io_digit_extras,
            "admitted_record_upper_bytes":len(encode(upper_record))+1+source_digit_extras+io_digit_extras}


def main():
    source, source_ref = pin(SOURCE,"b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931")
    v856, observed_ref = pin(V856,"f1bcc73018480f336354e357c0098dea2d8c8e69da1b74c934a51c8eb99f5e0a")
    terminal, terminal_ref = pin(V917,"9892390b24f28a3f4e4696b74f371c213d60b5c429819109abbc7fe8191b5a49")
    observed = json.loads(v856)["evidence"]["supervisor_witness"]
    witness, witness_ref = pin(Path(observed["path"]),observed["sha256"],observed["bytes"])
    assert witness_ref == observed
    first = witness.splitlines(keepends=True)[0]
    row = json.loads(first)
    assert row["stage"] == "ADMITTED" and encode(row)+b"\n" == first and len(first) == 84493
    source_rows = row["value"]["PRE_QPC_COST"]["source_reads"]
    observed_system = sum("system_metadata_buffer_requests" in item for item in source_rows)
    assert len(source_rows) == 166 and sum(item["kind"] == "runtime" for item in source_rows) == 152
    control, names, columns, unique_system_cap = path_and_read_shape(source)
    caps = {"read_requested":64*1024*1024,"io_attempts":8192,"supervisor_api_calls":8192}
    archived = byte_envelope(row,caps,13,152,observed_system,names,columns)
    unique = byte_envelope(row,caps,control,152,unique_system_cap,names,columns)
    repeated = byte_envelope(row,caps,control,152,152,names,columns)
    assert archived["admitted_record_upper_bytes"] >= len(first)
    room = json.loads(terminal)["conditional_ADMITTED_room_min"]
    assert room == 94510
    for case in (unique,repeated):
        case["conditional_nonfinal_margin_bytes"] = room - case["admitted_record_upper_bytes"]
    result = {"schema":"g2-v918-r47-admitted-record-width/1","state":"R47_ADMITTED_CONDITIONAL_ENVELOPE_RECONCILED",
              "sources":{"supervisor":source_ref,"V856":observed_ref,"witness":observed,"V917":terminal_ref},
              "selected_preflight_caps":caps,"observed_ADMITTED_bytes":len(first),"fixed_candidate_control_reads":control,
              "snapshot_callsite_count_upper":len(names),"selected_unique_system_paths_upper":unique_system_cap,
              "archived_fixture_envelope":archived,"conditional_unique_runtime_paths":unique,
              "conditional_runtime_path_repetition":repeated,"ADMITTED_room_from_V917":room,
              "approved_formal_R7_upper":None,"formal_R47_starts":0,"new_role_starts":0,
              "scope":"Successful preflight ADMITTED only, under V856-derived numeric caps and V917 room. R849 has no approved runtime roster or aggregate resource ceiling."}
    with (HERE/"admitted_envelope.unapproved.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,indent=2,ensure_ascii=False)
        out.write("\n")
    print(json.dumps({key:result[key] for key in ("state","observed_ADMITTED_bytes","conditional_unique_runtime_paths",
                                                "conditional_runtime_path_repetition")}))


if __name__ == "__main__":
    main()
